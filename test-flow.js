const { chromium } = require('playwright');

async function testBirthEntryFlow() {
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({
    viewport: { width: 390, height: 844 }
  });
  const page = await context.newPage();

  console.log('🚀 Starting birth entry flow test...\n');

  try {
    // Step 1: Go to home page
    console.log('1️⃣ Loading home page...');
    await page.goto('http://localhost:5050/home', { waitUntil: 'networkidle', timeout: 15000 });
    await page.screenshot({ path: 'test-results/flow-01-home.png' });
    console.log('   ✅ Home page loaded\n');

    // Step 2: Click "Enter Birth Details"
    console.log('2️⃣ Clicking "Enter Birth Details"...');
    await page.click('text=Enter Birth Details');
    await page.waitForTimeout(1000);
    await page.screenshot({ path: 'test-results/flow-02-birth-date.png' });
    console.log('   ✅ Birth entry form loaded\n');

    // Step 3: Fill in date of birth (Date step)
    console.log('3️⃣ Filling date of birth...');
    await page.fill('input[placeholder="Your name (optional)"]', 'Test User');
    await page.fill('input[placeholder="15"]', '15');
    await page.selectOption('select', { label: 'August' });
    await page.fill('input[placeholder="1978"]', '1985');
    await page.screenshot({ path: 'test-results/flow-03-date-filled.png' });
    console.log('   ✅ Date filled: 15 August 1985\n');

    // Step 4: Click Continue to time step
    console.log('4️⃣ Moving to time step...');
    await page.click('text=Continue');
    await page.waitForTimeout(500);
    await page.screenshot({ path: 'test-results/flow-04-time.png' });
    console.log('   ✅ Time entry step\n');

    // Step 5: Fill time of birth
    console.log('5️⃣ Filling time of birth...');
    await page.fill('input[placeholder="12"]', '10');
    await page.fill('input[placeholder="45"]', '30');
    await page.click('text=AM');
    await page.screenshot({ path: 'test-results/flow-05-time-filled.png' });
    console.log('   ✅ Time filled: 10:30 AM\n');

    // Step 6: Continue to place
    console.log('6️⃣ Moving to place step...');
    await page.click('button:has-text("Continue")');
    await page.waitForTimeout(500);
    await page.screenshot({ path: 'test-results/flow-06-place.png' });
    console.log('   ✅ Place entry step\n');

    // Step 7: Fill place
    console.log('7️⃣ Filling place of birth...');
    const cityInput = page.locator('input[placeholder*="Karimnagar"]');
    if (await cityInput.isVisible()) {
      await cityInput.fill('Mumbai');
    } else {
      await page.fill('input[type="text"]:last-of-type', 'Mumbai');
    }
    await page.screenshot({ path: 'test-results/flow-07-place-filled.png' });
    console.log('   ✅ Place filled: Mumbai, India\n');

    // Step 8: Continue to ayanamsha
    console.log('8️⃣ Moving to ayanamsha step...');
    await page.click('button:has-text("Continue")');
    await page.waitForTimeout(500);
    await page.screenshot({ path: 'test-results/flow-08-ayanamsha.png' });
    console.log('   ✅ Ayanamsha selection step\n');

    // Step 9: Select Lahiri (default, just continue)
    console.log('9️⃣ Selecting Lahiri ayanamsha...');
    await page.click('text=Lahiri (Chitrapaksha)');
    await page.screenshot({ path: 'test-results/flow-09-ayanamsha-selected.png' });
    await page.click('button:has-text("Continue")');
    await page.waitForTimeout(500);
    console.log('   ✅ Lahiri ayanamsha selected\n');

    // Step 10: Reliability step
    console.log('🔟 Selecting birth time reliability...');
    await page.screenshot({ path: 'test-results/flow-10-reliability.png' });
    await page.click('text=Birth certificate');
    await page.click('button:has-text("Continue")');
    await page.waitForTimeout(500);
    console.log('   ✅ Birth certificate reliability selected\n');

    // Step 11: Confirm step
    console.log('1️⃣1️⃣ Confirmation step...');
    await page.screenshot({ path: 'test-results/flow-11-confirm.png' });
    console.log('   ✅ Confirmation screen\n');

    // Step 12: Submit and compute chart
    console.log('1️⃣2️⃣ Computing chart...');
    await page.click('text=Cast my chart');

    // Wait for chart computation (can take a few seconds)
    await page.waitForTimeout(5000);
    await page.screenshot({ path: 'test-results/flow-12-computing.png' });

    // Wait for navigation to chart page or check for results
    try {
      await page.waitForURL('**/chart**', { timeout: 15000 });
      console.log('   ✅ Navigated to chart page!\n');
    } catch (e) {
      console.log('   ⏳ Still on same page, checking for results...\n');
    }

    // Step 13: Take final screenshot
    console.log('1️⃣3️⃣ Taking final screenshot...');
    await page.waitForTimeout(2000);
    await page.screenshot({ path: 'test-results/flow-13-result.png', fullPage: true });
    console.log('   ✅ Final screenshot taken\n');

    // Check current URL
    const currentUrl = page.url();
    console.log(`📍 Current URL: ${currentUrl}\n`);

    // Take screenshot of home dashboard if redirected
    if (currentUrl.includes('/chart') || currentUrl.includes('/home')) {
      await page.screenshot({ path: 'test-results/flow-14-dashboard.png', fullPage: true });
      console.log('   ✅ Dashboard/Chart screenshot taken\n');
    }

    console.log('✨ Flow test completed successfully!\n');
    console.log('📸 Screenshots saved in test-results/flow-*.png\n');

  } catch (error) {
    console.error('❌ Error during test:', error.message);
    await page.screenshot({ path: 'test-results/flow-error.png' });
    console.log('   📸 Error screenshot saved\n');
  } finally {
    await browser.close();
  }
}

testBirthEntryFlow();
