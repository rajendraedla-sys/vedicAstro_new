// UI Verification Test Suite for JyotishAI
const { test, expect } = require('@playwright/test');

const BASE_URL = 'http://localhost:5050';

test.describe('JyotishAI UI Verification', () => {

  test('Home page loads correctly', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');

    // Take screenshot
    await page.screenshot({ path: 'tests/screenshots/01-home.png', fullPage: true });

    // Check title
    await expect(page).toHaveTitle(/JyotishAI/);

    // Check navigation exists
    const nav = page.locator('nav');
    await expect(nav).toBeVisible();

    console.log('✓ Home page loaded successfully');
  });

  test('Navigate to Chart screen', async ({ page }) => {
    await page.goto(BASE_URL + '/chart');
    await page.waitForLoadState('networkidle');

    await page.screenshot({ path: 'tests/screenshots/02-chart.png', fullPage: true });
    console.log('✓ Chart screen loaded');
  });

  test('Navigate to Forecast screen', async ({ page }) => {
    await page.goto(BASE_URL + '/forecast');
    await page.waitForLoadState('networkidle');

    // Wait a bit for any API calls
    await page.waitForTimeout(2000);

    await page.screenshot({ path: 'tests/screenshots/03-forecast.png', fullPage: true });

    // Check for error messages
    const errorText = await page.locator('text=Failed to generate').count();
    if (errorText > 0) {
      console.log('⚠ Found forecast error message');

      // Check network requests
      page.on('response', response => {
        if (response.url().includes('forecast')) {
          console.log(`API Call: ${response.url()} - Status: ${response.status()}`);
        }
      });
    }

    console.log('✓ Forecast screen loaded');
  });

  test('Navigate to Life River screen', async ({ page }) => {
    await page.goto(BASE_URL + '/river');
    await page.waitForLoadState('networkidle');

    await page.screenshot({ path: 'tests/screenshots/04-river.png', fullPage: true });
    console.log('✓ Life River screen loaded');
  });

  test('Navigate to Feedback screen', async ({ page }) => {
    await page.goto(BASE_URL + '/feedback');
    await page.waitForLoadState('networkidle');

    await page.screenshot({ path: 'tests/screenshots/05-feedback.png', fullPage: true });
    console.log('✓ Feedback screen loaded');
  });

  test('Check API routes in network', async ({ page }) => {
    const apiCalls = [];

    page.on('request', request => {
      if (request.url().includes('/api/')) {
        apiCalls.push({
          url: request.url(),
          method: request.method()
        });
      }
    });

    page.on('response', response => {
      if (response.url().includes('/api/')) {
        const call = apiCalls.find(c => c.url === response.url());
        if (call) {
          call.status = response.status();
        }
      }
    });

    // Go to forecast to trigger API calls
    await page.goto(BASE_URL + '/forecast');
    await page.waitForTimeout(3000);

    console.log('\n=== API Calls Made ===');
    apiCalls.forEach(call => {
      const status = call.status || 'pending';
      const icon = status === 200 ? '✓' : status === 404 ? '✗' : '?';
      console.log(`${icon} [${call.method}] ${call.url} -> ${status}`);
    });

    // Fail if any 404s
    const failures = apiCalls.filter(c => c.status === 404);
    if (failures.length > 0) {
      console.log('\n⚠ FAILED API CALLS:');
      failures.forEach(f => console.log(`  - ${f.url}`));
    }

    expect(failures.length).toBe(0);
  });
});
