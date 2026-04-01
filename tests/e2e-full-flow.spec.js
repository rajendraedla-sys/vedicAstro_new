// Full E2E Test - Enter birth details and test forecast
const { test, expect } = require('@playwright/test');

const BASE_URL = 'http://localhost:5050';

test.describe('Full E2E Flow', () => {

  test('Complete user journey: Birth -> Chart -> Forecast', async ({ page }) => {
    // Track all API calls
    const apiCalls = [];
    page.on('request', req => {
      if (req.url().includes('/api/') || req.url().includes('/chart') || req.url().includes('/session')) {
        console.log(`[REQ] ${req.method()} ${req.url()}`);
        apiCalls.push({ method: req.method(), url: req.url(), status: null });
      }
    });
    page.on('response', res => {
      if (res.url().includes('/api/') || res.url().includes('/chart') || res.url().includes('/session')) {
        console.log(`[RES] ${res.status()} ${res.url()}`);
        const call = apiCalls.find(c => c.url === res.url() && !c.status);
        if (call) call.status = res.status();
      }
    });

    // Step 1: Go to home page
    console.log('\n=== Step 1: Home Page ===');
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    await page.screenshot({ path: 'tests/screenshots/e2e-01-home.png' });

    // Step 2: Click Enter Birth Details
    console.log('\n=== Step 2: Navigate to Birth Entry ===');
    await page.click('text=Enter Birth Details');
    await page.waitForLoadState('networkidle');
    await page.screenshot({ path: 'tests/screenshots/e2e-02-birth-entry.png' });

    // Step 3: Fill in birth details
    console.log('\n=== Step 3: Fill Birth Details ===');

    // Check what form fields exist
    const nameInput = page.locator('input[name="name"], input[placeholder*="name" i]').first();
    const dobInput = page.locator('input[type="date"], input[name="dob"]').first();
    const tobInput = page.locator('input[type="time"], input[name="tob"]').first();
    const pobInput = page.locator('input[name="pob"], input[placeholder*="place" i], input[placeholder*="city" i]').first();

    // Try to fill the form
    if (await nameInput.isVisible()) {
      await nameInput.fill('Test User');
      console.log('Filled name');
    }
    if (await dobInput.isVisible()) {
      await dobInput.fill('1990-05-15');
      console.log('Filled DOB');
    }
    if (await tobInput.isVisible()) {
      await tobInput.fill('10:30');
      console.log('Filled TOB');
    }
    if (await pobInput.isVisible()) {
      await pobInput.fill('Mumbai');
      console.log('Filled POB');
    }

    await page.screenshot({ path: 'tests/screenshots/e2e-03-filled-form.png' });

    // Step 4: Submit the form
    console.log('\n=== Step 4: Submit Form ===');
    const submitBtn = page.locator('button[type="submit"], button:has-text("Generate"), button:has-text("Compute"), button:has-text("Create")').first();
    if (await submitBtn.isVisible()) {
      await submitBtn.click();
      await page.waitForTimeout(3000); // Wait for chart computation
      console.log('Form submitted');
    }

    await page.screenshot({ path: 'tests/screenshots/e2e-04-after-submit.png' });

    // Step 5: Navigate to Forecast
    console.log('\n=== Step 5: Go to Forecast ===');
    await page.click('text=Forecast');
    await page.waitForTimeout(5000); // Wait for forecast to load
    await page.screenshot({ path: 'tests/screenshots/e2e-05-forecast.png' });

    // Check for errors
    const errorText = await page.locator('text=Failed').count();
    const loadingSpinner = await page.locator('.animate-spin').count();

    console.log('\n=== Results ===');
    console.log('Error messages found:', errorText);
    console.log('Loading spinners found:', loadingSpinner);

    // Check API calls
    console.log('\n=== API Calls Summary ===');
    const forecastCalls = apiCalls.filter(c => c.url.includes('forecast'));
    forecastCalls.forEach(c => {
      const correct = c.url.includes('deep-matrix');
      console.log(`${correct ? '✓' : '✗'} [${c.status || 'pending'}] ${c.method} ${c.url}`);
    });

    const failed = apiCalls.filter(c => c.status === 404);
    if (failed.length > 0) {
      console.log('\n⚠ FAILED CALLS (404):');
      failed.forEach(c => console.log(`  ${c.url}`));
    }
  });

  test('Direct forecast test with existing session', async ({ page }) => {
    // Use the user's actual session ID
    const sessionId = 'session_1774251415452_5r7h08y0g';

    console.log('Testing with session:', sessionId);

    // Track API calls
    page.on('request', req => {
      if (req.url().includes('forecast')) {
        console.log(`[REQ] ${req.method()} ${req.url()}`);
      }
    });
    page.on('response', res => {
      if (res.url().includes('forecast')) {
        console.log(`[RES] ${res.status()} ${res.url()}`);
      }
    });

    // Set the session in localStorage
    await page.goto(BASE_URL);
    await page.evaluate((sid) => {
      const state = {
        state: {
          sessionId: sid,
          hasChart: true,
          trustScore: 50,
          eventsCount: 0,
          birthData: { name: 'Test', dob: '1990-05-15' },
          chartDigest: {
            lagna: 'Aries',
            lagna_degree: 15.5,
            nakshatra: 'Ashwini',
            active_dasha: {
              maha_dasha: 'Moon',
              antar_dasha: 'Jupiter',
              start: '2020-01',
              end: '2030-01'
            },
            planets: {
              Sun: { sign: 'Taurus', house: 2, degree: 25.3 },
              Moon: { sign: 'Cancer', house: 4, degree: 12.7 }
            },
            yogas: []
          }
        },
        version: 0
      };
      localStorage.setItem('jyotish-store', JSON.stringify(state));
    }, sessionId);

    // Reload to apply localStorage
    await page.reload();
    await page.waitForLoadState('networkidle');

    // Go to forecast
    await page.goto(BASE_URL + '/forecast');
    await page.waitForTimeout(5000);

    await page.screenshot({ path: 'tests/screenshots/e2e-forecast-session.png' });

    // Check page content
    const pageContent = await page.content();
    const hasError = pageContent.includes('Failed to generate');
    const hasLoading = pageContent.includes('Analyzing');
    const hasTimeline = pageContent.includes('FORECAST TIMELINE') || pageContent.includes('KEY PERIODS');

    console.log('\nPage state:');
    console.log('- Has error:', hasError);
    console.log('- Is loading:', hasLoading);
    console.log('- Has timeline:', hasTimeline);
  });
});
