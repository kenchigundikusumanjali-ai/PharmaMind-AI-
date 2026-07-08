import math
from datetime import timedelta

import pandas as pd
from sklearn.linear_model import LinearRegression

from backend.database import get_connection


def forecast_demand(horizon=7):
    conn = get_connection()
    medicines = conn.execute('SELECT name, stock FROM medicines').fetchall()
    sales_rows = conn.execute(
        'SELECT medicine_name, sale_date, SUM(quantity) as quantity FROM sales GROUP BY medicine_name, sale_date ORDER BY sale_date'
    ).fetchall()
    conn.close()

    medicine_stock = {row['name']: row['stock'] for row in medicines}
    sales_df = pd.DataFrame([dict(row) for row in sales_rows])

    if not medicines:
        return {
            'forecasts': [],
            'total_predicted_7_day_demand': 0,
            'reorder_alert_count': 0,
            'depletion_alert_count': 0,
            'urgent_reorder_suggestions': [],
        }

    if not sales_df.empty:
        sales_df['sale_date'] = pd.to_datetime(sales_df['sale_date'])
        sales_df['min_date'] = sales_df.groupby('medicine_name')['sale_date'].transform('min')
        sales_df['day_index'] = (sales_df['sale_date'] - sales_df['min_date']).dt.days
    else:
        sales_df = pd.DataFrame(columns=['medicine_name', 'sale_date', 'quantity', 'day_index'])

    forecasts = []
    for medicine_name, current_stock in medicine_stock.items():
        subset = sales_df[sales_df['medicine_name'] == medicine_name].sort_values('sale_date')
        last_date = subset['sale_date'].max() if not subset.empty else pd.Timestamp.today()

        if len(subset) >= 3:
            model = LinearRegression()
            model.fit(subset[['day_index']], subset['quantity'])
            next_indices = [[subset['day_index'].max() + offset] for offset in range(1, horizon + 1)]
            predicted_values = [max(0, float(model.predict([idx])[0])) for idx in next_indices]
        elif len(subset) > 0:
            mean_demand = float(subset['quantity'].mean())
            predicted_values = [max(0, mean_demand) for _ in range(horizon)]
        else:
            predicted_values = [0.0 for _ in range(horizon)]

        future_dates = [
            (last_date + timedelta(days=offset)).strftime('%Y-%m-%d')
            for offset in range(1, horizon + 1)
        ]

        daily_forecast = [int(round(v)) for v in predicted_values]
        total_demand = sum(daily_forecast)
        avg_daily = total_demand / horizon if horizon > 0 else 0
        depletion_days = None
        if avg_daily > 0:
            if current_stock <= 0 and total_demand > 0:
                depletion_days = 0
            else:
                depletion_days = math.ceil(current_stock / avg_daily)

        suggested_reorder = max(0, int(math.ceil(total_demand - current_stock)))
        forecasts.append({
            'medicine_name': medicine_name,
            'current_stock': current_stock,
            'predicted_7_day_demand': total_demand,
            'future_dates': future_dates,
            'future_daily_forecast': daily_forecast,
            'average_daily_demand': round(avg_daily, 2),
            'depletion_days': depletion_days,
            'suggested_reorder_quantity': suggested_reorder,
        })

    urgent_reorder_suggestions = sorted(
        [item for item in forecasts if item['suggested_reorder_quantity'] > 0],
        key=lambda item: (item['depletion_days'] if item['depletion_days'] is not None else 999, -item['predicted_7_day_demand'])
    )[:5]
    depletion_alert_count = sum(1 for item in forecasts if item['depletion_days'] is not None and item['depletion_days'] <= 7)
    reorder_alert_count = len([item for item in forecasts if item['suggested_reorder_quantity'] > 0])
    total_predicted_7_day_demand = sum(item['predicted_7_day_demand'] for item in forecasts)

    return {
        'forecasts': forecasts,
        'total_predicted_7_day_demand': total_predicted_7_day_demand,
        'reorder_alert_count': reorder_alert_count,
        'depletion_alert_count': depletion_alert_count,
        'urgent_reorder_suggestions': urgent_reorder_suggestions,
    }
