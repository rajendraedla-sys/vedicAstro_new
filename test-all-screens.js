const { chromium } = require('playwright');

async function testAllScreens() {
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({
    viewport: { width: 390, height: 844 }
  });
  const page = await context.newPage();

  console.log('Analyzing all screens for duplicates and flow issues...\n');

  try {
    // 1. HOME screen (no chart yet)
    console.log('1. HOME SCREEN (no chart)');
    await page.goto('http://localhost:5050/home', { waitUntil: 'networkidle', timeout: 15000 });
    await page.waitForTimeout(1000);
    await page.screenshot({ path: 'test-results/screen-01-home-nochart.png', fullPage: true });
    console.log('   Screenshot saved\n');

    // 2. BIRTH ENTRY screen - fill and compute chart
    console.log('2. BIRTH ENTRY - Computing chart...');
    await page.goto('http://localhost:5050/birth', { waitUntil: 'networkidle', timeout: 15000 });
    await page.waitForTimeout(500);
    await page.screenshot({ path: 'test-results/screen-02-birth.png', fullPage: true });

    // Fill birth details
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
    } else {
      await page.fill('input[type="text"]:last-of-type', 'Mumbai');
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
    await page.waitForTimeout(6000); // Wait for chart computation
    console.log('   Chart computed!\n');

    // 3. CHART screen (with chart)
    console.log('3. CHART SCREEN (with chart)');
    await page.goto('http://localhost:5050/chart', { waitUntil: 'networkidle', timeout: 15000 });
    await page.waitForTimeout(1000);
    await page.screenshot({ path: 'test-results/screen-03-chart.png', fullPage: true });
    console.log('   Screenshot saved\n');

    // 4. HOME screen (with chart)
    console.log('4. HOME SCREEN (with chart)');
    await page.goto('http://localhost:5050/home', { waitUntil: 'networkidle', timeout: 15000 });
    await page.waitForTimeout(1000);
    await page.screenshot({ path: 'test-results/screen-04-home-withchart.png', fullPage: true });
    console.log('   Screenshot saved\n');

    // 5. VERIFY/NADI screen (with chart - should show physical traits, not birth form)
    console.log('5. VERIFY/NADI SCREEN (with chart)');
    await page.goto('http://localhost:5050/nadi', { waitUntil: 'networkidle', timeout: 15000 });
    await page.waitForTimeout(1000);
    await page.screenshot({ path: 'test-results/screen-05-verify.png', fullPage: true });
    const currentUrl = page.url();
    console.log(`   URL: ${currentUrl}`);
    console.log('   Screenshot saved\n');

    // 6. FORECAST screen (with chart)
    console.log('6. FORECAST SCREEN (with chart)');
    await page.goto('http://localhost:5050/forecast', { waitUntil: 'networkidle', timeout: 15000 });
    await page.waitForTimeout(2000);
    await page.screenshot({ path: 'test-results/screen-06-forecast.png', fullPage: true });
    console.log('   Screenshot saved\n');

    // 7. ORACLE screen (with chart)
    console.log('7. ORACLE SCREEN (with chart)');
    await page.goto('http://localhost:5050/oracle', { waitUntil: 'networkidle', timeout: 15000 });
    await page.waitForTimeout(1000);
    await page.screenshot({ path: 'test-results/screen-07-oracle.png', fullPage: true });
    console.log('   Screenshot saved\n');

    // 8. FEEDBACK screen
    console.log('8. FEEDBACK SCREEN');
    await page.goto('http://localhost:5050/feedback', { waitUntil: 'networkidle', timeout: 15000 });
    await page.waitForTimeout(1000);
    await page.screenshot({ path: 'test-results/screen-08-feedback.png', fullPage: true });
    console.log('   Screenshot saved\n');

    // 9. Check navigation bar
    console.log('9. NAVIGATION TEST');
    await page.goto('http://localhost:5050/home', { waitUntil: 'networkidle', timeout: 15000 });
    await page.waitForTimeout(500);

    const navItems = await page.locator('nav button, nav a').all();
    console.log(`   Found ${navItems.length} nav items:`);
    for (let i = 0; i < navItems.length; i++) {
      const text = await navItems[i].textContent();
      console.log(`   - ${text.trim()}`);
    }

    console.log('\n✅ All screenshots saved in test-results/screen-*.png\n');

  } catch (error) {
    console.error('Error:', error.message);
    await page.screenshot({ path: 'test-results/screen-error.png' });
  } finally {
    await browser.close();
  }
}

testAllScreens();
