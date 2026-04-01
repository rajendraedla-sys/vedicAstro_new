// Forecast API Test - Tests the actual API calls with a chart session
const { test, expect } = require('@playwright/test');

const BASE_URL = 'http://localhost:5050';
const API_URL = 'http://localhost:8100';

test.describe('Forecast API Verification', () => {

  test('Test forecast API directly', async ({ request }) => {
    // First, check Deep Matrix status
    const statusRes = await request.get(`${API_URL}/api/deep-matrix/status`);
    expect(statusRes.ok()).toBeTruthy();
    const status = await statusRes.json();
    console.log('Deep Matrix Status:', JSON.stringify(status, null, 2));

    // Test forecast generation
    const forecastRes = await request.post(
      `${API_URL}/api/deep-matrix/forecast/generate?session_id=test_session&years_ahead=1`
    );

    console.log('Forecast API Response Status:', forecastRes.status());

    if (forecastRes.ok()) {
      const forecast = await forecastRes.json();
      console.log('Forecast generated successfully!');
      console.log('- Windows:', forecast.windows?.length || 0);
      console.log('- Categories:', Object.keys(forecast.category_forecasts || {}).join(', '));
      console.log('- Overall outlook:', forecast.overall_outlook?.substring(0, 50) + '...');
    } else {
      const error = await forecastRes.text();
      console.log('Forecast API Error:', error);
    }

    expect(forecastRes.ok()).toBeTruthy();
  });

  test('Verify frontend calls correct API endpoint', async ({ page }) => {
    const apiCalls = [];

    // Intercept all API requests
    page.on('request', request => {
      const url = request.url();
      if (url.includes('/api/')) {
        apiCalls.push({
          url: url,
          method: request.method(),
          timestamp: Date.now()
        });
        console.log(`[REQUEST] ${request.method()} ${url}`);
      }
    });

    page.on('response', response => {
      const url = response.url();
      if (url.includes('/api/')) {
        console.log(`[RESPONSE] ${response.status()} ${url}`);
      }
    });

    // Set localStorage to simulate having a chart
    await page.goto(BASE_URL);
    await page.evaluate(() => {
      const state = {
        state: {
          sessionId: 'test_playwright_session',
          hasChart: true,
          trustScore: 50,
          chartDigest: {
            lagna: 'Aries',
            active_dasha: {
              maha_dasha: 'Moon',
              antar_dasha: 'Jupiter',
              start: '2020-01',
              end: '2030-01'
            },
            planets: {},
            yogas: []
          }
        },
        version: 0
      };
      localStorage.setItem('jyotish-store', JSON.stringify(state));
    });

    // Navigate to forecast page
    await page.goto(BASE_URL + '/forecast');
    await page.waitForTimeout(5000); // Wait for API calls

    // Take screenshot
    await page.screenshot({ path: 'tests/screenshots/forecast-with-chart.png', fullPage: true });

    console.log('\n=== All API Calls Made ===');
    apiCalls.forEach(call => {
      console.log(`${call.method} ${call.url}`);
    });

    // Check if the correct endpoint was called
    const forecastCalls = apiCalls.filter(c => c.url.includes('forecast'));
    console.log('\n=== Forecast API Calls ===');
    forecastCalls.forEach(call => {
      const isCorrect = call.url.includes('deep-matrix/forecast');
      console.log(`${isCorrect ? '✓' : '✗'} ${call.url}`);
    });

    // Verify correct endpoint is being used
    const wrongEndpoint = forecastCalls.some(c =>
      c.url.includes('/api/forecast/generate') && !c.url.includes('deep-matrix')
    );

    if (wrongEndpoint) {
      console.log('\n⚠ WARNING: Frontend is calling wrong endpoint!');
      console.log('Expected: /api/deep-matrix/forecast/generate');
      console.log('Got: /api/forecast/generate');
    }

    expect(wrongEndpoint).toBeFalsy();
  });

  test('Create chart and test full flow', async ({ page, request }) => {
    // First create a chart via API
    const chartData = {
      name: "Test User",
      dob: "1990-05-15",
      tob: "10:30",
      pob: "Mumbai, India",
      lat: 19.0760,
      lon: 72.8777,
      tz: 5.5
    };

    console.log('Creating chart...');
    const chartRes = await request.post(`${API_URL}/chart/compute`, {
      data: chartData
    });

    if (chartRes.ok()) {
      const chart = await chartRes.json();
      console.log('Chart created:', chart.session_id);
      console.log('Lagna:', chart.digest?.lagna);
      console.log('Active Dasha:', chart.digest?.active_dasha?.maha_dasha);

      // Now test forecast with this session
      const forecastRes = await request.post(
        `${API_URL}/api/deep-matrix/forecast/generate?session_id=${chart.session_id}&years_ahead=5`
      );

      if (forecastRes.ok()) {
        const forecast = await forecastRes.json();
        console.log('\nForecast generated:');
        console.log('- Windows:', forecast.windows?.length);
        console.log('- Overall:', forecast.overall_outlook);

        // Save to file for inspection
        const fs = require('fs');
        fs.writeFileSync('tests/forecast-output.json', JSON.stringify(forecast, null, 2));
        console.log('- Saved to tests/forecast-output.json');
      } else {
        console.log('Forecast failed:', await forecastRes.text());
      }
    } else {
      console.log('Chart creation failed:', await chartRes.text());
    }
  });
});
