import os
from flask import Flask, render_template
from flask_caching import Cache

# Import Database & Models
from models import db
from database import init_db

# Import Services
from services.data_loader import get_data
from services.recommender import build_recommendation_engine

# Import Blueprints
from routes.dashboard import dashboard_bp
from routes.search import search_bp
from routes.recommendations import recommendations_bp

# Initialize Flask
app = Flask(__name__)

# Configure Caching
app.config['CACHE_TYPE'] = 'SimpleCache'
app.config['CACHE_DEFAULT_TIMEOUT'] = 300
cache = Cache(app)

# Initialize Database
init_db(app)

# Register Blueprints
app.register_blueprint(dashboard_bp)
app.register_blueprint(search_bp)
app.register_blueprint(recommendations_bp)


@app.before_request
def initialize_app():
    """Ensure data and recommendation models are loaded before handling requests."""
    if getattr(app, '_data_loaded', False) is False:
        # Load dataset into memory for recommendation engine
        get_data()
        # Build recommendation engine
        build_recommendation_engine()
        app._data_loaded = True


@app.route('/')
def index():
    return render_template('index.html')


if __name__ == '__main__':
    # Initial trigger so it's ready when the server starts
    with app.app_context():
        get_data()
        build_recommendation_engine()
    app._data_loaded = True
    
    # Respect PORT environment variable for deployment compatibility
    port = int(os.environ.get("PORT", 5001))
    app.run(debug=True, host='0.0.0.0', port=port)
