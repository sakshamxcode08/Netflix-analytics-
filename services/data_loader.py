import os
import pandas as pd
from models import Content, db
import json

# In-memory store for the dataset (still useful for performance in recommendation tasks)
_df_cache = None


def get_data(force_refresh=False):
    """
    Loads the Netflix dataset from the SQLite database.
    Returns the Pandas DataFrame or an empty DataFrame if not found.
    """
    global _df_cache

    if not force_refresh and _df_cache is not None:
        return _df_cache

    try:
        # Fetching all records from database
        records = Content.query.all()
        if not records:
            print("Database is empty. Please run the migration script.")
            return pd.DataFrame()

        # Convert records to a list of dicts
        # Note: We need to handle the reviews specially if we still want them in the DF
        data = []
        for r in records:
            d = {
                'show_id': r.show_id,
                'type': r.type,
                'title': r.title,
                'director': r.director,
                'cast': r.cast,
                'country': r.country,
                'date_added': r.date_added,
                'release_year': r.release_year,
                'rating': r.rating,
                'duration': r.duration,
                'listed_in': r.listed_in,
                'description': r.description,
                'year_added': r.year_added,
                'content_age': r.content_age,
                'decade': r.decade,
                'duration_minutes': r.duration_minutes,
                'number_of_cast_members': r.number_of_cast_members,
                'genre_count': r.genre_count,
                'popularity_score': r.popularity_score,
                'average_rating': r.average_rating,
                'user_reviews': r.user_reviews
            }
            data.append(d)
        
        _df_cache = pd.DataFrame(data)
        print(f"Dataset successfully loaded from SQLite. Shape: {_df_cache.shape}")
        return _df_cache
    except Exception as e:
        print(f"Error loading dataset from database: {e}")
        return pd.DataFrame()


def reload_data():
    """Forces a refresh of the cached dataframe."""
    return get_data(force_refresh=True)
