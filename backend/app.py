from pathlib import Path

from flask import Flask, jsonify, send_file

from backend.analytics_routes import analytics_bp
from backend.api import api
from backend.database import init_db, seed_data

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FRONTEND_DIR = PROJECT_ROOT / 'frontend'

app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path='/static')
app.register_blueprint(api)
app.register_blueprint(analytics_bp)


@app.before_request
def ensure_db_ready():
    init_db()
    seed_data()


@app.route('/')
def home():
    return send_file(PROJECT_ROOT / 'medical_store_system.html')


@app.route('/analytics')
def analytics_page():
    return send_file(FRONTEND_DIR / 'analytics.html')


@app.route('/analytics/forecast-details')
def analytics_forecast_details_page():
    return send_file(FRONTEND_DIR / 'forecast_details.html')


if __name__ == '__main__':
    app.run(debug=True)
