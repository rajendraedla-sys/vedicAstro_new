const { chromium } = require('playwright');

async function takeScreenshots() {
  const browser = await chromium.launch();
  const context = await browser.newContext({
    viewport: { width: 390, height: 844 } // iPhone 12 Pro size
  });
  const page = await context.newPage();

  const routes = [
    { path: '/home', name: 'home' },
    { path: '/story', name: 'story' },
    { path: '/nadi', name: 'nadi' },
    { path: '/chart', name: 'chart' },
    { path: '/forecast', name: 'forecast' },
    { path: '/patterns', name: 'patterns' },
    { path: '/oracle', name: 'oracle' },
    { path: '/events', name: 'events' },
    { path: '/feedback', name: 'feedback' },
    { path: '/river', name: 'river' },
    { path: '/birth', name: 'birth' },
  ];

  for (const route of routes) {
    try {
      await page.goto(`http://localhost:5050${route.path}`, {
        waitUntil: 'networkidle',
        timeout: 10000
      });
      await page.waitForTimeout(1000);
      await page.screenshot({
        path: `test-results/${route.name}.png`,
        fullPage: true
      });
      console.log(`Screenshot taken: ${route.name}`);
    } catch (e) {
      console.log(`Failed to capture ${route.name}: ${e.message}`);
    }
  }

  await browser.close();
  console.log('Done!');
}

takeScreenshots();
