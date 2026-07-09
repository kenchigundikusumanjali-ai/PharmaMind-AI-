async function loadForecastDetails() {
  try {
    const forecast = await fetch('/api/analytics/forecast').then(r => r.json());
    const select = document.getElementById('medicineSelect');
    const medicines = forecast.forecasts || [];

    select.innerHTML = medicines.map(item => `<option value="${item.medicine_name}">${item.medicine_name}</option>`).join('');
    if (medicines.length === 0) {
      document.getElementById('forecastSummaryContent').innerHTML = '<p>No forecast data available.</p>';
      return;
    }

    // Check for medicine parameter in URL
    const params = new URLSearchParams(window.location.search);
    const selectedMedicine = params.get('medicine');
    if (selectedMedicine) {
      const decodedMedicine = decodeURIComponent(selectedMedicine);
      const exists = medicines.some(item => item.medicine_name === decodedMedicine);
      if (exists) {
        select.value = decodedMedicine;
      }
    }

    function renderDetails(name) {
      const details = medicines.find(item => item.medicine_name === name);
      if (!details) return;

      document.getElementById('forecastSummaryContent').innerHTML = `
        <div class="forecast-summary-grid">
          <div><strong>Current Stock:</strong> ${details.current_stock}</div>
          <div><strong>Baseline Demand:</strong> ${details.average_daily_demand}</div>
          <div><strong>7-Day Demand:</strong> ${details.predicted_7_day_demand}</div>
          <div><strong>Reorder Qty:</strong> ${details.suggested_reorder_quantity}</div>
          <div><strong>Depletion In:</strong> ${details.depletion_days !== null ? details.depletion_days + ' days' : 'N/A'}</div>
        </div>
      `;

      renderForecastChart(details.future_dates, details.future_daily_forecast, details.medicine_name);
    }

    select.addEventListener('change', () => renderDetails(select.value));
    renderDetails(select.value);
  } catch (error) {
    console.error('Forecast details load failed:', error);
    document.getElementById('forecastSummaryContent').innerHTML = '<p class="text-gray-600">Unable to load forecast details.</p>';
  }
}

function renderForecastChart(labels, values, title) {
  const ctx = document.getElementById('medicineForecastChart').getContext('2d');
  if (window.medicineForecastChart) {
    window.medicineForecastChart.destroy();
  }

  window.medicineForecastChart = new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label: `${title} demand forecast`,
        data: values,
        backgroundColor: '#0f766e',
        borderColor: '#0f766e',
        borderWidth: 1,
      }]
    },
    options: {
      responsive: true,
      plugins: {
        legend: { display: false }
      },
      scales: {
        x: { ticks: { color: '#374151' } },
        y: { beginAtZero: true, ticks: { color: '#374151' } }
      }
    }
  });
}

window.addEventListener('DOMContentLoaded', loadForecastDetails);
