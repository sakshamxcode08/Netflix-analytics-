from flask import Blueprint, request, jsonify
from services.recommender import get_recommendations

recommendations_bp = Blueprint('recommendations', __name__)


@recommendations_bp.route('/api/recommend')
def recommend():
    title = request.args.get('title', '').strip()

    if not title:
        return jsonify(
            {"error": "No title provided. Use ?title=MovieName"}), 400

    results = get_recommendations(title, top_n=10)

    if isinstance(results, dict) and 'error' in results:
        return jsonify(results), 404

    return jsonify(results)
