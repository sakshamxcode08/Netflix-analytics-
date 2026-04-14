import os
from flask_sqlalchemy import SQLAlchemy
from models import db, Content

def init_db(app):
    """
    Initializes the database and creates tables if they don't exist.
    """
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///netflix_analysis.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    
    with app.app_context():
        # This will create the sqlite file if it doesn't exist
        db.create_all()
        print("Database initialized successfully.")
