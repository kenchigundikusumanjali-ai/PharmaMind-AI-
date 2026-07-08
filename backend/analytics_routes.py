from flask import Blueprint, jsonify

from backend.analytics import (
    get_analytics_summary,
    get_analytics_forecast,
    get_category_sales_data,
    get_daily_sales_data,
    get_inventory_value_data,
    get_medicine_forecast_details,
    get_monthly_revenue_data,
    get_stock_status_data,
    get_top_medicines_data,
    get_weekly_sales_data,
)

analytics_bp = Blueprint('analytics_bp', __name__)


@analytics_bp.route('/api/analytics/summary', methods=['GET'])
def summary():
    return jsonify(get_analytics_summary())


@analytics_bp.route('/api/analytics/forecast', methods=['GET'])
def forecast():
    return jsonify(get_analytics_forecast())


@analytics_bp.route('/api/analytics/forecast/details/<path:medicine_name>', methods=['GET'])
def forecast_details(medicine_name):
    details = get_medicine_forecast_details(medicine_name)
    if details is None:
        return jsonify({'error': 'Medicine forecast not found'}), 404
    return jsonify(details)


@analytics_bp.route('/api/analytics/charts/daily-sales', methods=['GET'])
def daily_sales_chart():
    return jsonify(get_daily_sales_data())


@analytics_bp.route('/api/analytics/charts/weekly-sales', methods=['GET'])
def weekly_sales_chart():
    return jsonify(get_weekly_sales_data())


@analytics_bp.route('/api/analytics/charts/monthly-revenue', methods=['GET'])
def monthly_revenue_chart():
    return jsonify(get_monthly_revenue_data())


@analytics_bp.route('/api/analytics/charts/top-medicines', methods=['GET'])
def top_medicines_chart():
    return jsonify(get_top_medicines_data())


@analytics_bp.route('/api/analytics/charts/category-sales', methods=['GET'])
def category_sales_chart():
    return jsonify(get_category_sales_data())


@analytics_bp.route('/api/analytics/charts/inventory-value', methods=['GET'])
def inventory_value_chart():
    return jsonify(get_inventory_value_data())


@analytics_bp.route('/api/analytics/charts/stock-status', methods=['GET'])
def stock_status_chart():
    return jsonify(get_stock_status_data())
