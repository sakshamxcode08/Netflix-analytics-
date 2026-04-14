import pandas as pd
from datetime import datetime
import random
import hashlib


def preprocess_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Cleans and engineers new features for the Netflix dataset.
    """
    # 1. Cleaning Missing Values
    df['rating'] = df['rating'].fillna('Unknown')
    df['country'] = df['country'].fillna('Unknown')
    df['director'] = df['director'].fillna('Unknown')
    df['cast'] = df['cast'].fillna('Unknown')
    df['date_added'] = pd.to_datetime(df['date_added'], errors='coerce')

    # Drop rows without a title or description (Critical fields)
    df = df.dropna(subset=['title', 'description'])

    # Remove direct duplicates
    df = df.drop_duplicates(subset=['title', 'type', 'release_year'])

    # 2. Feature Engineering

    # year_added
    df['year_added'] = df['date_added'].dt.year

    # content_age (Current year - release year)
    current_year = datetime.now().year
    df['content_age'] = current_year - df['release_year']

    # decade
    df['decade'] = (df['release_year'] // 10) * 10

    # duration_minutes
    def extract_minutes(duration_str):
        try:
            if pd.isna(duration_str):
                return 0
            if 'min' in str(duration_str):
                return int(str(duration_str).replace(' min', '').strip())
            return 0  # TV Shows usually have 'Seasons' here
        except BaseException:
            return 0

    df['duration_minutes'] = df['duration'].apply(extract_minutes)

    # number_of_cast_members
    def count_cast(cast_str):
        if cast_str == 'Unknown' or pd.isna(cast_str):
            return 0
        return len(str(cast_str).split(','))

    df['number_of_cast_members'] = df['cast'].apply(count_cast)

    # genre_count
    def count_genres(genre_str):
        if pd.isna(genre_str):
            return 0
        return len(str(genre_str).split(','))

    df['genre_count'] = df['listed_in'].apply(count_genres)

    # popularity_score (Heuristic based on recentness and number of cast members)
    # Give a slight bump to newer movies and movies with larger ensemble casts.
    df['popularity_score'] = (1 / (df['content_age'] + 1)) * \
        50 + (df['number_of_cast_members'] * 0.5)

    # User Reviews & Average Rating
    def apply_reviews(row):
        return generate_mock_rating(row['title'], row['release_year'])

    def generate_mock_rating(title, year):
        seed = int(
            hashlib.sha256(
                f"{title}{year}".encode('utf-8')).hexdigest(),
            16) % 10000
        random.seed(seed)

        rating = round(random.uniform(2.5, 4.9), 1)

        positive_reviews = [
            "Incredible storytelling and captivating visuals.",
            "One of the best titles I've seen in a while.",
            "A bit slow in the middle, but totally worth the watch.",
            "Must-watch! The cinematography is stunning.",
            "Highly recommended for fans of this genre."
        ]
        mixed_reviews = [
            "It was decent, but I felt the ending was rushed.",
            "Average. Nothing special, but entertaining enough.",
            "The premise was good, but the execution fell flat in parts.",
            "Some good performances, but the pacing was off."
        ]
        negative_reviews = [
            "Honestly, a disappointment. I expected much better.",
            "Very slow and boring. Wouldn't recommend.",
            "The plot was confusing and disjointed."
        ]

        num_reviews = random.randint(2, 4)
        pool = positive_reviews if rating >= 4.0 else (
            mixed_reviews if rating >= 3.0 else negative_reviews)

        if rating >= 4.0 and random.random() > 0.7:
            pool = pool + mixed_reviews
        elif rating < 3.0 and random.random() > 0.8:
            pool = pool + mixed_reviews

        selected_reviews = random.sample(pool, min(num_reviews, len(pool)))
        names = [
            "Alex M.",
            "Jordan T.",
            "Sam_2099",
            "MovieStar",
            "CriticX",
            "Taylor R.",
            "Riley K."]
        reviewers = random.sample(names, len(selected_reviews))

        formatted_reviews = [{"user": reviewers[i], "text": selected_reviews[i]}
                             for i in range(len(selected_reviews))]
        return pd.Series([rating, formatted_reviews])

    df[['average_rating', 'user_reviews']] = df.apply(apply_reviews, axis=1)

    return df
