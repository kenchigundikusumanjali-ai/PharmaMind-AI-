import math
from pathlib import Path

import pandas as pd
from sklearn.linear_model import LinearRegression


def simple_forecast(csv_path, horizon=7):
    csv_path = Path(csv_path)
    if not csv_path.exists():
        raise FileNotFoundError(f'CSV file not found: {csv_path}')

    data = pd.read_csv(csv_path)
    if data.empty:
        return {}

    if 'medicine_name' not in data.columns and 'medicine' in data.columns:
        data = data.rename(columns={'medicine': 'medicine_name'})

    if 'medicine_name' not in data.columns or 'sale_date' not in data.columns or 'quantity' not in data.columns:
        raise ValueError('CSV must contain medicine_name, sale_date, and quantity columns')

    data['sale_date'] = pd.to_datetime(data['sale_date'])
    grouped = data.groupby(['medicine_name', 'sale_date'], as_index=False)['quantity'].sum()

    forecasts = {}
    for medicine, subset in grouped.groupby('medicine_name'):
        subset = subset.sort_values('sale_date')
        subset['day_index'] = (subset['sale_date'] - subset['sale_date'].min()).dt.days

        if len(subset) >= 3:
            model = LinearRegression()
            model.fit(subset[['day_index']], subset['quantity'])
            start_index = int(subset['day_index'].max())
            prediction_indices = [[start_index + i] for i in range(1, horizon + 1)]
            predictions = [max(0, int(round(model.predict([idx])[0]))) for idx in prediction_indices]
        else:
            avg = int(round(subset['quantity'].mean())) if len(subset) else 0
            predictions = [avg] * horizon

        forecasts[medicine] = predictions

    return forecasts


def predict_stock_depletion(current_stock, daily_forecast):
    if current_stock <= 0:
        return 0 if sum(daily_forecast) > 0 else None

    if not daily_forecast:
        return None

    average_demand = sum(daily_forecast) / len(daily_forecast)
    if average_demand <= 0:
        return None

    return math.ceil(current_stock / average_demand)


def recommend_reorder_quantity(current_stock, daily_forecast, safety_buffer=0):
    total_demand = sum(daily_forecast)
    suggested = max(0, int(math.ceil(total_demand - current_stock + safety_buffer)))
    return suggested
