// Debug forecast issue
const { test, expect } = require('@playwright/test');

const BASE_URL = 'http://localhost:5050';

test('Debug forecast with correct store format', async ({ page }) => {
  // Capture console errors
  const consoleErrors = [];
  page.on('console', msg => {
    if (msg.type() === 'error') {
      consoleErrors.push(msg.text());
    }
  });

  // Capture network failures
  const networkFailures = [];
  page.on('response', response => {
    if (!response.ok() && response.url().includes('/api/')) {
      networkFailures.push({
        url: response.url(),
        status: response.status(),
        statusText: response.statusText()
      });
    }
  });

  // Go to page first
  await page.goto(BASE_URL);

  // Set localStorage with CORRECT Zustand format
  await page.evaluate(() => {
    // Zustand persist format
    const store = {
      state: {
        sessionId: 'test_debug_session_123',
        trustScore: 50,
        hasChart: true,
        chartDigest: {
          lagna: 'Aries',
          lagna_degree: 15.5,
          nakshatra: 'Ashwini',
          nakshatra_pada: 2,
          lagna_nakshatra: 'Ashwini',
          birth_data: { dob: '1990-05-15' },
          active_dasha: {
            maha_dasha: 'Moon',
            antar_dasha: 'Jupiter',
            start: '2020-01',
            end: '2030-01',
            antar_start: '2024-01',
            antar_end: '2025-06'
          },
          planets: {
            Sun: { sign: 'Taurus', house: 2, degree: 25.3, nakshatra: 'Rohini', pada: 1 },
            Moon: { sign: 'Cancer', house: 4, degree: 12.7, nakshatra: 'Pushya', pada: 2 },
            Mars: { sign: 'Aries', house: 1, degree: 8.5, nakshatra: 'Ashwini', pada: 3 },
            Mercury: { sign: 'Gemini', house: 3, degree: 18.2, nakshatra: 'Ardra', pada: 1 },
            Jupiter: { sign: 'Sagittarius', house: 9, degree: 5.8, nakshatra: 'Moola', pada: 1 },
            Venus: { sign: 'Taurus', house: 2, degree: 10.3, nakshatra: 'Rohini', pada: 4 },
            Saturn: { sign: 'Capricorn', house: 10, degree: 22.1, nakshatra: 'Shravana', pada: 2 },
            Rahu: { sign: 'Aquarius', house: 11, degree: 15.6 },
            Ketu: { sign: 'Leo', house: 5, degree: 15.6 }
          },
          houses: {},
          yogas: [
            { name: 'Gaja Kesari', strength: 'strong' },
            { name: 'Budha Aditya', strength: 'moderate' }
          ]
        },
        svg: null,
        birthData: { name: 'Test User', dob: '1990-05-15' },
        currentScreen: 'forecast'
      },
      version: 0
    };
    localStorage.setItem('jyotishai-store', JSON.stringify(store));
    console.log('Store set:', localStorage.getItem('jyotishai-store'));
  });

  // Reload to pick up localStorage
  await page.reload();
  await page.waitForLoadState('networkidle');

  // Check what's in the store now
  const storeValue = await page.evaluate(() => {
    return localStorage.getItem('jyotishai-store');
  });
  console.log('Store value after reload:', storeValue?.substring(0, 200) + '...');

  // Navigate to forecast
  console.log('\nNavigating to forecast...');
  await page.goto(BASE_URL + '/forecast');

  // Wait for API calls
  await page.waitForTimeout(5000);

  // Take screenshot
  await page.screenshot({ path: 'tests/screenshots/debug-forecast.png', fullPage: true });

  // Report findings
  console.log('\n=== Console Errors ===');
  consoleErrors.forEach(e => console.log('  ', e));

  console.log('\n=== Network Failures ===');
  networkFailures.forEach(f => console.log(`  [${f.status}] ${f.url}`));

  // Check page content
  const html = await page.content();
  if (html.includes('Chart Required')) {
    console.log('\n⚠ Page shows "Chart Required" - store not hydrated');
  } else if (html.includes('Failed to generate')) {
    console.log('\n⚠ Page shows "Failed to generate" - API error');
  } else if (html.includes('FORECAST TIMELINE') || html.includes('Life Forecast')) {
    console.log('\n✓ Forecast is displaying');
  } else if (html.includes('Analyzing')) {
    console.log('\n⏳ Still loading...');
  }

  // Check if hasChart is true
  const hasChart = await page.evaluate(() => {
    const store = JSON.parse(localStorage.getItem('jyotishai-store') || '{}');
    return store.state?.hasChart;
  });
  console.log('\nhasChart in store:', hasChart);
});
