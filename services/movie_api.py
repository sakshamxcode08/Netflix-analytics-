import requests
import urllib.parse
from flask import current_app
from functools import lru_cache

TMDB_URL = "https://api.themoviedb.org/3/search/multi"
API_KEY = "5dde4ad507b13575a3befcdd253993ff"
POSTER_BASE_URL = "https://image.tmdb.org/t/p/w500"

@lru_cache(maxsize=1000)
def fetch_movie_metadata(title, year=None):
    """
    Fetches movie metadata (including Poster and imdbRating) from TMDB API.
    """
    safe_title = urllib.parse.quote_plus(title)
    url = f"{TMDB_URL}?api_key={API_KEY}&query={safe_title}"

    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()
        
        results = data.get("results", [])
        if not results:
            current_app.logger.warning(f"TMDB API did not find title: {title}")
            return None
            
        # Try to find a match by year if provided to enhance accuracy
        best_match = results[0] # Default to top result
        if year:
            try:
                year_str = str(int(year))
                for res in results:
                    release_date = res.get("release_date") or res.get("first_air_date") or ""
                    if release_date.startswith(year_str):
                        best_match = res
                        break
            except (ValueError, TypeError):
                pass
                
        # Format the result to match what the frontend expects
        poster_path = best_match.get("poster_path")
        poster_url = f"{POSTER_BASE_URL}{poster_path}" if poster_path else "N/A"
        
        return {
            "Title": best_match.get("title") or best_match.get("name"),
            "Poster": poster_url,
            "imdbRating": str(round(best_match.get("vote_average", 0), 1)) if best_match.get("vote_average") else "N/A",
            "Plot": best_match.get("overview", "N/A"),
            "Genre": "N/A" # Simplify matching TMDB genre IDs for now
        }
            
    except requests.exceptions.RequestException as e:
        current_app.logger.error(f"Error fetching data from TMDB API: {e}")
        return None
