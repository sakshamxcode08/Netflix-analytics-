from flask import Blueprint, jsonify
from services.analytics import get_kpis, get_dashboard_charts, get_insights
from services.data_loader import reload_data

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/api/dashboard/kpis')
def kpis():
    data = get_kpis()
    return jsonify(data)


@dashboard_bp.route('/api/dashboard/charts')
def charts():
    data = get_dashboard_charts()
    return jsonify(data)


@dashboard_bp.route('/api/dashboard/insights')
def insights():
    data = get_insights()
    return jsonify(data)


@dashboard_bp.route('/api/refresh_data')
def refresh():
    # In a real scenario, this would trigger Kaggle download.
    # For now, we just force reload the Local CSV.
    reload_data()
    return jsonify(
        {"success": True, "message": "Cache refreshed successfully!"})
