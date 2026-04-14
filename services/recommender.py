import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from services.data_loader import get_data

# In-memory store for the similarity matrix so we don't have to compute it
# on every request
_similarity_matrix = None
_indices = None


def build_recommendation_engine():
    """
    Builds the TF-IDF matrix from genres, description, and cast,
    and computes the cosine similarity matrix.
    """
    global _similarity_matrix, _indices
    df = get_data()

    if df.empty:
        return

    print("Building Recommendation Engine...")

    # Fill NAs to avoid errors during concatenation
    df['description'] = df['description'].fillna('')
    df['listed_in'] = df['listed_in'].fillna('')
    df['cast'] = df['cast'].fillna('')

    # Combine relevant textual data
    df['combined_features'] = df['listed_in'] + \
        " " + df['description'] + " " + df['cast']

    # Initialize TF-IDF Vectorizer
    # We remove english stop words to improve accuracy
    tfidf = TfidfVectorizer(stop_words='english')

    # Construct the TF-IDF matrix
    tfidf_matrix = tfidf.fit_transform(df['combined_features'])

    # Compute the cosine similarity matrix
    # Note: Use linear_kernel if memory is an issue, but cosine_similarity is
    # fine for ~8k records
    _similarity_matrix = cosine_similarity(tfidf_matrix, tfidf_matrix)

    # Construct a reverse mapping of indices and movie titles
    # Keep the first movie if there are duplicates with the same title
    _indices = pd.Series(df.index, index=df['title']).drop_duplicates()
    print("Recommendation Engine Ready.")


def get_recommendations(title: str, top_n: int = 10):
    """
    Returns the top N recommended titles similar to the given title,
    along with their similarity scores.
    """
    global _similarity_matrix, _indices
    df = get_data()

    if _similarity_matrix is None or _indices is None:
        build_recommendation_engine()

    if df.empty or _similarity_matrix is None:
        return []

    if title not in _indices:
        return {"error": f"Title '{title}' not found in the dataset."}

    # Get the index of the title
    idx = _indices[title]

    # Get pairwise similarity scores of all movies with that movie
    sim_scores = list(enumerate(_similarity_matrix[idx]))

    # Sort the movies based on similarity scores
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)

    # Get the scores of the `top_n` most similar movies (ignoring the first
    # one which is the movie itself)
    sim_scores = sim_scores[1:top_n + 1]

    # Get the movie indices and their similarity scores
    top_indices = [i[0] for i in sim_scores]
    top_scores = [round(i[1], 4) for i in sim_scores]

    # Fetch the titles and other metadata for the top recommendations
    recommended_df = df.iloc[top_indices][['title',
                                           'type',
                                           'release_year',
                                           'rating',
                                           'duration',
                                           'listed_in',
                                           'description',
                                           'director',
                                           'cast',
                                           'average_rating',
                                           'user_reviews']]
    recommended_df['similarity_score'] = top_scores

    # Replace NAs with empty strings for proper JSON serialization
    recommended_df = recommended_df.fillna('')

    return recommended_df.to_dict(orient='records')
