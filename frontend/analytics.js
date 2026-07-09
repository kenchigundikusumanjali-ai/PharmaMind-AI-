async function loadAnalytics() {
  try {
    const summaryResponse = await fetch('/api/analytics/summary');
    const summary = await summaryResponse.json();

    const cardsContainer = document.getElementById('cards');
    cardsContainer.innerHTML = `
      <div class="card"><h3>Today Revenue</h3><div class="value">$${summary.today_sales.toFixed(2)}</div></div>
      <div class="card"><h3>Week Revenue</h3><div class="value">$${summary.weekly_sales.toFixed(2)}</div></div>
      <div class="card"><h3>Month Revenue</h3><div class="value">$${summary.monthly_revenue.toFixed(2)}</div></div>
      <div class="card"><h3>Total Orders</h3><div class="value">${summary.total_orders}</div></div>
      <div class="card"><h3>Avg. Order Value</h3><div class="value">$${summary.average_order_value.toFixed(2)}</div></div>
      <div class="card"><h3>Inventory Value</h3><div class="value">$${summary.total_inventory_value.toFixed(2)}</div></div>
      <div class="card"><h3>Low Stock</h3><div class="value">${summary.low_stock_count}</div></div>
      <div class="card"><h3>Out of Stock</h3><div class="value">${summary.out_of_stock_count}</div></div>
    `;

    const aiInsights = document.getElementById('aiInsights');
    aiInsights.innerHTML = `
      <div class="card"><h3>Predicted Demand</h3><div class="value">${summary.predicted_demand}</div></div>
      <div class="card"><h3>Suggested Reorder</h3><div class="value">${summary.suggested_reorder_quantity}</div></div>
      <div class="card"><h3>Low Stock Risk</h3><div class="value">${summary.low_stock_risk}%</div><div class="meta">${summary.low_stock_risk_level}</div></div>
      <div class="card"><h3>Near Expiry</h3><div class="value">${summary.near_expiry_count}</div></div>
      <div class="card"><h3>Top Seller</h3><div class="value">${summary.top_selling_medicines.length ? summary.top_selling_medicines[0].medicine_name : 'N/A'}</div></div>
    `;

    const businessList = document.getElementById('businessInsightsList');
    businessList.innerHTML = summary.business_insights.map(item => `<li>${item}</li>`).join('');

    const topMedicines = summary.top_selling_medicines;
    document.getElementById('topMedicinesList').innerHTML = topMedicines.map(item => `<li>${item.medicine_name} — ${item.total_qty} units ($${item.total_revenue.toFixed(2)})</li>`).join('');
    document.getElementById('lowStockList').innerHTML = summary.low_stock_medicines.map(item => `<li>${item.name} — ${item.stock} left</li>`).join('');
    document.getElementById('outOfStockList').innerHTML = summary.out_of_stock_medicines.map(item => `<li>${item.name}</li>`).join('');

    const [daily, weekly, monthly, categorySales, inventoryValue, stockStatus, forecast] = await Promise.all([
      fetch('/api/analytics/charts/daily-sales').then(r => r.json()),
      fetch('/api/analytics/charts/weekly-sales').then(r => r.json()),
      fetch('/api/analytics/charts/monthly-revenue').then(r => r.json()),
      fetch('/api/analytics/charts/category-sales').then(r => r.json()),
      fetch('/api/analytics/charts/inventory-value').then(r => r.json()),
      fetch('/api/analytics/charts/stock-status').then(r => r.json()),
      fetch('/api/analytics/forecast').then(r => r.json())
    ]);

    renderChart('dailySalesChart', 'line', daily.labels, daily.values, 'Daily Sales Trend');
    renderChart('weeklySalesChart', 'bar', weekly.labels, weekly.values, 'Weekly Revenue');
    renderChart('monthlyRevenueChart', 'bar', monthly.labels, monthly.values, 'Monthly Revenue');
    renderChart('categorySalesChart', 'pie', categorySales.labels, categorySales.values, 'Sales by Category');
    renderChart('inventoryValueChart', 'doughnut', inventoryValue.labels, inventoryValue.values, 'Inventory Value by Category');
    renderChart('stockStatusChart', 'doughnut', stockStatus.labels, stockStatus.values, 'Stock Status');

    renderForecastRecommendations(forecast);
    renderForecastSummaryLink();
  } catch (error) {
    console.error('Analytics load failed:', error);
  }
}

function renderChart(canvasId, type, labels, values, title, horizontal = false) {
  const ctx = document.getElementById(canvasId).getContext('2d');
  new Chart(ctx, {
    type,
    data: {
      labels,
      datasets: [{
        label: title,
        data: values,
        backgroundColor: ['#0f766e', '#14b8a6', '#2dd4bf', '#5eead4', '#99f6e4', '#f59e0b', '#ef4444', '#6366f1', '#8b5cf6', '#ec4899'],
        borderColor: '#0f766e',
        borderWidth: 1,
        fill: type === 'line',
      }]
    },
    options: {
      responsive: true,
      plugins: {
        legend: { display: type !== 'line' },
        title: { display: false }
      },
      indexAxis: horizontal ? 'y' : 'x',
      scales: {
        x: { ticks: { color: '#374151' } },
        y: { beginAtZero: true, ticks: { color: '#374151' } }
      }
    }
  });
}

function renderForecastRecommendations(forecast) {
  const container = document.getElementById('forecastRecommendations');
  if (!forecast || !forecast.urgent_reorder_suggestions.length) {
    container.innerHTML = '<p class="text-gray-600">No urgent reorder suggestions at this time.</p>';
    return;
  }

  container.innerHTML = `
    <div class="grid gap-4">
      <div class="forecast-widget bg-white rounded-2xl p-4 border border-teal-100 shadow-sm">
        <h4 class="font-semibold text-teal-700">7-Day Demand</h4>
        <p class="text-3xl font-bold mt-2">${forecast.total_predicted_7_day_demand}</p>
        <p class="text-sm text-gray-500 mt-1">units expected across all medicines</p>
      </div>
      <div class="forecast-widget bg-white rounded-2xl p-4 border border-orange-100 shadow-sm">
        <h4 class="font-semibold text-orange-600">Reorder Alerts</h4>
        <p class="text-3xl font-bold mt-2">${forecast.reorder_alert_count}</p>
        <p class="text-sm text-gray-500 mt-1">medicines need restock soon</p>
      </div>
      <div class="forecast-widget bg-white rounded-2xl p-4 border border-red-100 shadow-sm">
        <h4 class="font-semibold text-red-600">Depletion Alerts</h4>
        <p class="text-3xl font-bold mt-2">${forecast.depletion_alert_count}</p>
        <p class="text-sm text-gray-500 mt-1">medicines may deplete within 7 days</p>
      </div>
    </div>
    <div class="mt-6 space-y-4">
      ${forecast.urgent_reorder_suggestions.map(item => `
        <div class="bg-slate-50 border border-slate-200 rounded-2xl p-4 cursor-pointer hover:bg-slate-100 transition" onclick="navigateToForecastDetails('${encodeURIComponent(item.medicine_name)}')">
          <div class="flex justify-between items-center mb-2">
            <div>
              <div class="font-semibold">${item.medicine_name}</div>
              <div class="text-sm text-gray-500">Stock: ${item.current_stock} | Predicted 7-day demand: ${item.predicted_7_day_demand}</div>
            </div>
            <div class="text-teal-700 font-bold">Reorder: ${item.suggested_reorder_quantity}</div>
          </div>
          <div class="text-sm text-gray-600">Expected depletion in ${item.depletion_days !== null ? item.depletion_days + ' days' : 'N/A'}</div>
        </div>
      `).join('')}
    </div>
  `;
}

function navigateToForecastDetails(medicineName) {
  window.location.href = `/analytics/forecast-details?medicine=${medicineName}`;
}

function renderForecastSummaryLink() {
  const reportPanel = document.querySelector('.report-actions');
  if (reportPanel) {
    reportPanel.innerHTML = `<a href="/analytics/forecast-details" class="report-link">Open Forecast Details</a>`;
  }
}

window.addEventListener('DOMContentLoaded', loadAnalytics);
