from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class Content(db.Model):
    __tablename__ = 'netflix_content'
    
    show_id = db.Column(db.String(50), primary_key=True)
    type = db.Column(db.String(20), index=True)
    title = db.Column(db.String(255), index=True)
    director = db.Column(db.Text)
    cast = db.Column(db.Text)
    country = db.Column(db.String(255))
    date_added = db.Column(db.DateTime)
    release_year = db.Column(db.Integer, index=True)
    rating = db.Column(db.String(10))
    duration = db.Column(db.String(50))
    listed_in = db.Column(db.Text)
    description = db.Column(db.Text)
    
    # Feature engineered fields
    year_added = db.Column(db.Integer)
    content_age = db.Column(db.Integer)
    decade = db.Column(db.Integer)
    duration_minutes = db.Column(db.Integer)
    number_of_cast_members = db.Column(db.Integer)
    genre_count = db.Column(db.Integer)
    popularity_score = db.Column(db.Float)
    
    # Mock data fields
    average_rating = db.Column(db.Float)
    user_reviews_json = db.Column(db.Text) # Storing list as JSON string for SQLite

    @property
    def user_reviews(self):
        if not self.user_reviews_json:
            return []
        return json.loads(self.user_reviews_json)

    @user_reviews.setter
    def user_reviews(self, value):
        self.user_reviews_json = json.dumps(value)

    def to_dict(self):
        return {
            "show_id": self.show_id,
            "type": self.type,
            "title": self.title,
            "director": self.director,
            "cast": self.cast,
            "country": self.country,
            "release_year": self.release_year,
            "rating": self.rating,
            "duration": self.duration,
            "listed_in": self.listed_in,
            "description": self.description,
            "average_rating": self.average_rating,
            "user_reviews": self.user_reviews
        }
