from flask import Blueprint, request, jsonify, Response
from services.data_loader import get_data
from models import Content, db
import math
import pandas as pd
import io

search_bp = Blueprint('search', __name__)


@search_bp.route('/api/search')
def search():
    query = request.args.get('q', '').strip().lower()
    c_type = request.args.get('type', '').strip()  # 'Movie' or 'TV Show'
    genre = request.args.get('genre', '').strip()
    year_start = request.args.get('year_start', type=int)
    year_end = request.args.get('year_end', type=int)
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 20, type=int)

    # Base query
    base_query = Content.query

    # Apply text search across title, cast, and listed_in
    if query:
        search_filter = (
            Content.title.ilike(f'%{query}%') |
            Content.cast.ilike(f'%{query}%') |
            Content.listed_in.ilike(f'%{query}%')
        )
        base_query = base_query.filter(search_filter)

    # Apply type filter
    if c_type and c_type in ['Movie', 'TV Show']:
        base_query = base_query.filter(Content.type == c_type)

    # Apply genre filter
    if genre:
        base_query = base_query.filter(Content.listed_in.ilike(f'%{genre}%'))

    # Apply year range filter
    if year_start:
        base_query = base_query.filter(Content.release_year >= year_start)
    if year_end:
        base_query = base_query.filter(Content.release_year <= year_end)

    # Count total results for pagination
    total_results = base_query.count()
    total_pages = math.ceil(total_results / limit)

    # Fetch paginated results
    paginated_results = base_query.offset((page - 1) * limit).limit(limit).all()

    # Format results
    results_list = [r.to_dict() for r in paginated_results]

    return jsonify({
        "data": results_list,
        "pagination": {
            "total_results": total_results,
            "total_pages": total_pages,
            "current_page": page,
            "limit": limit
        }
    })


@search_bp.route('/api/metadata')
def get_metadata():
    """
    Fetches real movie metadata & poster from TMDB API for the frontend UI.
    """
    title = request.args.get('title')
    year = request.args.get('year')

    if not title:
        return jsonify({"error": "Title parameter is required"}), 400

    from services.movie_api import fetch_movie_metadata
    
    metadata = fetch_movie_metadata(title, year)
    
    if metadata:
        return jsonify(metadata)
    else:
        empty_res = {"Poster": "N/A", "imdbRating": "N/A"}
        return jsonify(empty_res), 404


@search_bp.route('/api/download_search')
def download_search():
    query = request.args.get('q', '').strip().lower()
    c_type = request.args.get('type', '').strip()
    genre = request.args.get('genre', '').strip()
    year_start = request.args.get('year_start', type=int)
    year_end = request.args.get('year_end', type=int)

    # Base query
    base_query = Content.query

    if query:
        search_filter = (
            Content.title.ilike(f'%{query}%') |
            Content.cast.ilike(f'%{query}%') |
            Content.listed_in.ilike(f'%{query}%')
        )
        base_query = base_query.filter(search_filter)

    if c_type and c_type in ['Movie', 'TV Show']:
        base_query = base_query.filter(Content.type == c_type)

    if genre:
        base_query = base_query.filter(Content.listed_in.ilike(f'%{genre}%'))

    if year_start:
        base_query = base_query.filter(Content.release_year >= year_start)
    if year_end:
        base_query = base_query.filter(Content.release_year <= year_end)

    filtered_records = base_query.all()
    
    # Convert to DataFrame for easy CSV generation
    data = []
    for r in filtered_records:
        data.append({
            'title': r.title,
            'type': r.type,
            'director': r.director,
            'cast': r.cast,
            'country': r.country,
            'release_year': r.release_year,
            'rating': r.rating,
            'duration': r.duration,
            'listed_in': r.listed_in,
            'description': r.description
        })
    
    df = pd.DataFrame(data)
    csv_data = df.to_csv(index=False)
    
    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=netflix_catalog_search.csv"}
    )
