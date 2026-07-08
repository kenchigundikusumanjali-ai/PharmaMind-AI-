from datetime import datetime, timedelta

from backend.database import get_connection
from ml.forecasting import forecast_demand


def get_analytics_summary():
    conn = get_connection()
    today = datetime.now().date()
    today_str = today.strftime('%Y-%m-%d')
    week_start = (today - timedelta(days=6)).strftime('%Y-%m-%d')
    month_start = today.replace(day=1).strftime('%Y-%m-01')

    today_sales = conn.execute(
        'SELECT COALESCE(SUM(grand_total), 0) FROM invoices WHERE DATE(created_at) = ?',
        (today_str,),
    ).fetchone()[0]
    weekly_sales = conn.execute(
        'SELECT COALESCE(SUM(grand_total), 0) FROM invoices WHERE DATE(created_at) BETWEEN ? AND ?',
        (week_start, today_str),
    ).fetchone()[0]
    monthly_revenue = conn.execute(
        'SELECT COALESCE(SUM(grand_total), 0) FROM invoices WHERE DATE(created_at) >= ?',
        (month_start,),
    ).fetchone()[0]
    total_orders = conn.execute('SELECT COUNT(*) FROM invoices').fetchone()[0]
    order_value = conn.execute('SELECT COALESCE(AVG(grand_total), 0) FROM invoices').fetchone()[0]

    total_medicines = conn.execute('SELECT COUNT(*) FROM medicines').fetchone()[0]
    low_stock_count = conn.execute('SELECT COUNT(*) FROM medicines WHERE stock < 50').fetchone()[0]
    out_of_stock = conn.execute('SELECT COUNT(*) FROM medicines WHERE stock = 0').fetchone()[0]
    inventory_value = conn.execute('SELECT COALESCE(SUM(stock * price), 0) FROM medicines').fetchone()[0]

    top_selling = conn.execute(
        'SELECT medicine_name, SUM(quantity) as total_qty, SUM(price) as total_revenue FROM sales GROUP BY medicine_name ORDER BY total_qty DESC LIMIT 10'
    ).fetchall()
    low_stock = conn.execute(
        'SELECT name, stock, price FROM medicines WHERE stock < 50 ORDER BY stock ASC LIMIT 10'
    ).fetchall()
    out_of_stock_items = conn.execute(
        'SELECT name, stock FROM medicines WHERE stock = 0 ORDER BY name'
    ).fetchall()

    conn.close()

    forecast = forecast_demand()
    total_predicted_demand = forecast.get('total_predicted_7_day_demand', 0)

    return {
        'today_sales': round(float(today_sales or 0), 2),
        'weekly_sales': round(float(weekly_sales or 0), 2),
        'monthly_revenue': round(float(monthly_revenue or 0), 2),
        'total_orders': total_orders,
        'average_order_value': round(float(order_value or 0), 2),
        'top_selling_medicines': [
            {
                'medicine_name': row['medicine_name'],
                'total_qty': row['total_qty'],
                'total_revenue': round(float(row['total_revenue'] or 0), 2),
            }
            for row in top_selling
        ],
        'low_stock_medicines': [dict(row) for row in low_stock],
        'out_of_stock_medicines': [dict(row) for row in out_of_stock_items],
        'total_inventory_value': round(float(inventory_value or 0), 2),
        'total_medicines': total_medicines,
        'low_stock_count': low_stock_count,
        'out_of_stock_count': out_of_stock,
        'predicted_demand': total_predicted_demand,
        'reorder_alert_count': forecast.get('reorder_alert_count', 0),
        'depletion_alert_count': forecast.get('depletion_alert_count', 0),
        'reorder_recommendations': forecast.get('urgent_reorder_suggestions', []),
    }


def get_analytics_forecast():
    return forecast_demand()


def get_daily_sales_data():
    conn = get_connection()
    rows = conn.execute(
        'SELECT sale_date, SUM(price) as revenue FROM sales GROUP BY sale_date ORDER BY sale_date'
    ).fetchall()
    conn.close()
    return {
        'labels': [row['sale_date'] for row in rows],
        'values': [round(float(row['revenue'] or 0), 2) for row in rows],
    }


def get_weekly_sales_data():
    conn = get_connection()
    today = datetime.now().date()
    dates = [(today - timedelta(days=offset)).strftime('%Y-%m-%d') for offset in range(6, -1, -1)]
    rows = conn.execute(
        'SELECT sale_date, SUM(price) as revenue FROM sales WHERE sale_date BETWEEN ? AND ? GROUP BY sale_date ORDER BY sale_date',
        (dates[0], dates[-1]),
    ).fetchall()
    conn.close()

    revenue_map = {row['sale_date']: round(float(row['revenue'] or 0), 2) for row in rows}
    return {
        'labels': dates,
        'values': [revenue_map.get(day, 0.0) for day in dates],
    }


def get_monthly_revenue_data():
    conn = get_connection()
    rows = conn.execute(
        'SELECT substr(sale_date, 1, 7) as month, SUM(price) as revenue FROM sales GROUP BY month ORDER BY month'
    ).fetchall()
    conn.close()
    return {
        'labels': [row['month'] for row in rows],
        'values': [round(float(row['revenue'] or 0), 2) for row in rows],
    }


def get_top_medicines_data():
    conn = get_connection()
    rows = conn.execute(
        'SELECT medicine_name, SUM(quantity) as total_qty FROM sales GROUP BY medicine_name ORDER BY total_qty DESC LIMIT 10'
    ).fetchall()
    conn.close()
    return {
        'labels': [row['medicine_name'] for row in rows],
        'values': [row['total_qty'] for row in rows],
    }


def get_category_sales_data():
    conn = get_connection()
    rows = conn.execute(
        "SELECT m.category, SUM(s.quantity) as total_qty FROM sales s JOIN medicines m ON m.name = s.medicine_name GROUP BY m.category"
    ).fetchall()
    conn.close()
    return {
        'labels': [row['category'] for row in rows],
        'values': [row['total_qty'] for row in rows],
    }


def get_inventory_value_data():
    conn = get_connection()
    rows = conn.execute(
        'SELECT category, SUM(stock * price) as value FROM medicines GROUP BY category ORDER BY value DESC'
    ).fetchall()
    conn.close()
    return {
        'labels': [row['category'] for row in rows],
        'values': [round(float(row['value'] or 0), 2) for row in rows],
    }


def get_stock_status_data():
    conn = get_connection()
    rows = conn.execute(
        'SELECT CASE WHEN stock = 0 THEN "Out of Stock" WHEN stock < 50 THEN "Low Stock" ELSE "In Stock" END as status, COUNT(*) as count FROM medicines GROUP BY status'
    ).fetchall()
    conn.close()
    return {
        'labels': [row['status'] for row in rows],
        'values': [row['count'] for row in rows],
    }
