import os
import pandas as pd
from flask import Flask
from models import db, Content
from services.data_loader import DATA_PATH
from utils.preprocessing import preprocess_data
from database import init_db
import json

def migrate():
    # Create a temporary Flask app to use the app context
    app = Flask(__name__)
    init_db(app)
    
    with app.app_context():
        # Check if data already exists
        if Content.query.first():
            print("Data already exists in database. Skipping migration.")
            return

        print(f"Loading data from {DATA_PATH}...")
        if not os.path.exists(DATA_PATH):
            print(f"Error: {DATA_PATH} not found.")
            return

        df = pd.read_csv(DATA_PATH)
        print("Preprocessing data...")
        df_clean = preprocess_data(df)

        print(f"Inserting {len(df_clean)} records into SQLite...")
        
        objects = []
        for _, row in df_clean.iterrows():
            content = Content(
                show_id=row['show_id'],
                type=row['type'],
                title=row['title'],
                director=row['director'],
                cast=row['cast'],
                country=row['country'],
                date_added=row['date_added'] if pd.notnull(row['date_added']) else None,
                release_year=int(row['release_year']),
                rating=row['rating'],
                duration=row['duration'],
                listed_in=row['listed_in'],
                description=row['description'],
                year_added=int(row['year_added']) if pd.notnull(row['year_added']) else None,
                content_age=int(row['content_age']),
                decade=int(row['decade']),
                duration_minutes=int(row['duration_minutes']),
                number_of_cast_members=int(row['number_of_cast_members']),
                genre_count=int(row['genre_count']),
                popularity_score=float(row['popularity_score']),
                average_rating=float(row['average_rating']),
                user_reviews_json=json.dumps(row['user_reviews'])
            )
            objects.append(content)
        
        db.session.bulk_save_objects(objects)
        db.session.commit()
        print("Migration completed successfully!")

if __name__ == "__main__":
    migrate()
