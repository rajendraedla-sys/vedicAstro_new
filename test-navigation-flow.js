const { chromium } = require('playwright');

async function testNavigationFlow() {
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({
    viewport: { width: 390, height: 844 }
  });
  const page = await context.newPage();

  console.log('Testing navigation flow with real user interactions...\n');

  try {
    // 1. Start at home
    console.log('1. HOME SCREEN');
    await page.goto('http://localhost:5050/home', { waitUntil: 'networkidle', timeout: 15000 });
    await page.waitForTimeout(1000);
    await page.screenshot({ path: 'test-results/nav-01-home.png', fullPage: true });
    console.log('   Screenshot saved\n');

    // 2. Enter birth details and compute chart
    console.log('2. BIRTH ENTRY - Computing chart...');
    await page.click('text=Enter Birth Details');
    await page.waitForTimeout(500);

    // Fill the form
    await page.fill('input[placeholder="Your name (optional)"]', 'Test User');
    await page.fill('input[placeholder="15"]', '15');
    await page.selectOption('select', { label: 'August' });
    await page.fill('input[placeholder="1978"]', '1985');
    await page.click('text=Continue');
    await page.waitForTimeout(500);

    await page.fill('input[placeholder="12"]', '10');
    await page.fill('input[placeholder="45"]', '30');
    await page.click('text=AM');
    await page.click('button:has-text("Continue")');
    await page.waitForTimeout(500);

    const cityInput = page.locator('input[placeholder*="Karimnagar"]');
    if (await cityInput.isVisible()) {
      await cityInput.fill('Mumbai');
    }
    await page.click('button:has-text("Continue")');
    await page.waitForTimeout(500);

    await page.click('text=Lahiri (Chitrapaksha)');
    await page.click('button:has-text("Continue")');
    await page.waitForTimeout(500);

    await page.click('text=Birth certificate');
    await page.click('button:has-text("Continue")');
    await page.waitForTimeout(500);

    await page.click('text=Cast my chart');
    await page.waitForURL('**/chart**', { timeout: 20000 });
    await page.waitForTimeout(2000);
    console.log('   Chart computed and navigated!\n');

    // 3. CHART SCREEN - should show the chart
    console.log('3. CHART SCREEN');
    await page.screenshot({ path: 'test-results/nav-02-chart.png', fullPage: true });
    console.log('   Screenshot saved\n');

    // 4. Navigate to VERIFY using nav bar
    console.log('4. VERIFY SCREEN (via nav)');
    await page.click('nav >> text=Verify');
    await page.waitForTimeout(1500);
    const verifyUrl = page.url();
    console.log(`   URL: ${verifyUrl}`);
    await page.screenshot({ path: 'test-results/nav-03-verify.png', fullPage: true });
    console.log('   Screenshot saved\n');

    // 5. Navigate to FORECAST using nav bar
    console.log('5. FORECAST SCREEN (via nav)');
    await page.click('nav >> text=Forecast');
    await page.waitForTimeout(2000);
    await page.screenshot({ path: 'test-results/nav-04-forecast.png', fullPage: true });
    console.log('   Screenshot saved\n');

    // 6. Navigate to ORACLE using nav bar
    console.log('6. ORACLE SCREEN (via nav)');
    await page.click('nav >> text=Oracle');
    await page.waitForTimeout(1500);
    await page.screenshot({ path: 'test-results/nav-05-oracle.png', fullPage: true });
    console.log('   Screenshot saved\n');

    // 7. Navigate to HOME using nav bar
    console.log('7. HOME SCREEN (via nav)');
    await page.click('nav >> text=Home');
    await page.waitForTimeout(1500);
    await page.screenshot({ path: 'test-results/nav-06-home-after.png', fullPage: true });
    console.log('   Screenshot saved\n');

    // 8. Back to CHART
    console.log('8. CHART SCREEN (via nav)');
    await page.click('nav >> text=Chart');
    await page.waitForTimeout(1500);
    await page.screenshot({ path: 'test-results/nav-07-chart-after.png', fullPage: true });
    console.log('   Screenshot saved\n');

    console.log('✅ Navigation flow test completed!\n');
    console.log('📸 Screenshots saved in test-results/nav-*.png\n');

  } catch (error) {
    console.error('Error:', error.message);
    await page.screenshot({ path: 'test-results/nav-error.png' });
  } finally {
    await browser.close();
  }
}

testNavigationFlow();
