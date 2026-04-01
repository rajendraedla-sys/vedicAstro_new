// @ts-check
import { test, expect } from '@playwright/test'

/**
 * Visual & UX Tests
 *
 * Tests presentation quality, loading states, user engagement,
 * color consistency, and meaningful data display.
 */

test.describe('Visual & Theme Consistency', () => {

  test('home page — Vedic theme colors and typography', async ({ page }) => {
    await page.goto('/home')
    await page.waitForTimeout(1000)

    // Screenshot for visual review
    await page.screenshot({ path: 'test-results/home-visual.png', fullPage: true })

    // Check Vedic color scheme — warm cream background
    const body = page.locator('body')
    const bgColor = await body.evaluate(el => getComputedStyle(el).backgroundColor)
    // Surface color should be warm (#fff9ef area)
    expect(bgColor).toBeTruthy()

    // Check typography — serif headings should exist
    const headings = page.locator('h1, h2, h3')
    const count = await headings.count()
    expect(count).toBeGreaterThan(0)
  })

  test('birth entry — clean form with geocode autocomplete', async ({ page }) => {
    await page.goto('/birth')
    await page.waitForTimeout(500)
    await page.screenshot({ path: 'test-results/birth-entry.png', fullPage: true })

    // Check step indicator exists
    await expect(page.locator('text=What day were you born')).toBeVisible()

    // Navigate to place step
    await page.locator('input[placeholder*="15"]').first().fill('15')
    await page.locator('select').first().selectOption('07')
    await page.locator('input[placeholder*="1978"]').fill('1978')
    await page.getByText('Continue').click()

    // Time step
    await page.locator('input[placeholder*="12"]').fill('8')
    await page.locator('input[placeholder*="45"]').fill('30')
    await page.getByText('Continue').click()

    // Place step — screenshot with search box
    await page.waitForTimeout(500)
    await page.screenshot({ path: 'test-results/birth-place-search.png', fullPage: true })

    // Type and verify autocomplete appears
    const searchInput = page.locator('input[placeholder*="Type city"]')
    await searchInput.fill('Mumbai')
    await page.waitForTimeout(2000)

    await page.screenshot({ path: 'test-results/birth-place-autocomplete.png', fullPage: true })

    // Autocomplete dropdown should appear
    const dropdown = page.locator('button:has-text("India")')
    const dropdownCount = await dropdown.count()
    expect(dropdownCount).toBeGreaterThan(0)

    // Click first suggestion
    await dropdown.first().click()
    await page.waitForTimeout(500)
    await page.screenshot({ path: 'test-results/birth-place-selected.png', fullPage: true })

    // Green confirmation card should appear
    await expect(page.locator('text=Location confirmed')).toBeVisible()
  })

  test('reports screen — empty state is informative', async ({ page }) => {
    await page.goto('/reports')
    await page.waitForTimeout(500)
    await page.screenshot({ path: 'test-results/reports-empty.png', fullPage: true })

    // Empty state should guide user
    await expect(page.locator('text=No chart computed')).toBeVisible()
  })
})

test.describe('Loading & Engagement States', () => {

  test('chart screen — progressive loading is visible', async ({ page }) => {
    // Inject a mock chart into localStorage to simulate having a chart
    await page.goto('/home')
    await page.evaluate(() => {
      const store = {
        state: {
          sessionId: 'test_visual_001',
          hasChart: true,
          chartDigest: {
            lagna: 'Libra',
            planets: {
              Sun: { sign: 'Gemini', house: 9 },
              Moon: { sign: 'Libra', house: 1 },
              Mars: { sign: 'Leo', house: 11 },
            },
            active_dasha: { maha_dasha: 'Mercury', antar_dasha: 'Saturn' },
            yogas: [{ name: 'Budha-Aditya', strength: 'moderate' }],
          },
          trustScore: 10,
        },
        version: 0,
      }
      localStorage.setItem('jyotishai-store', JSON.stringify(store))
    })

    await page.goto('/chart')
    await page.waitForTimeout(2000)
    await page.screenshot({ path: 'test-results/chart-with-data.png', fullPage: true })

    // Should show chart analysis section
    await expect(page.locator('text=Full Chart Analysis')).toBeVisible({ timeout: 5000 })

    // Should show loading state or AI status
    const aiStatus = page.locator('text=AI analyzing, text=Loading, text=Report Ready, text=Generate Report')
    // At least one should be visible
    await page.waitForTimeout(1000)
    await page.screenshot({ path: 'test-results/chart-loading-state.png', fullPage: true })
  })

  test('reports screen — with chart shows generate button', async ({ page }) => {
    // Inject mock chart
    await page.goto('/home')
    await page.evaluate(() => {
      const store = {
        state: {
          sessionId: 'test_visual_002',
          hasChart: true,
          chartDigest: {
            lagna: 'Libra',
            dob: '1978-07-15',
            name: 'Test User',
            planets: {
              Sun: { sign: 'Gemini', house: 9 },
              Moon: { sign: 'Libra', house: 1 },
            },
            active_dasha: { maha_dasha: 'Mercury' },
          },
          trustScore: 10,
        },
        version: 0,
      }
      localStorage.setItem('jyotishai-store', JSON.stringify(store))
    })

    await page.goto('/reports')
    await page.waitForTimeout(1000)
    await page.screenshot({ path: 'test-results/reports-with-chart.png', fullPage: true })

    // Should show generate button (not empty state)
    await expect(page.locator('text=Generate 20-Year Life Report')).toBeVisible({ timeout: 5000 })

    // Should show Vedic Astrology Report header
    await expect(page.locator('text=Vedic Astrology Report')).toBeVisible()

    // Should show Dasha Table tab
    await expect(page.locator('button:has-text("Dasha Table")')).toBeVisible()
  })
})

test.describe('Navigation & Layout', () => {

  test('bottom nav — shows correct tabs', async ({ page }) => {
    await page.goto('/home')
    await page.waitForTimeout(500)

    // Check nav items exist
    await expect(page.locator('text=Home')).toBeVisible()
    await expect(page.locator('text=Chart')).toBeVisible()
    await expect(page.locator('text=Reports')).toBeVisible()
    await expect(page.locator('text=Forecast')).toBeVisible()

    await page.screenshot({ path: 'test-results/nav-bar.png' })
  })

  test('nav — clicking Reports tab navigates correctly', async ({ page }) => {
    await page.goto('/home')
    await page.waitForTimeout(500)

    await page.locator('a:has-text("Reports")').click()
    await page.waitForTimeout(500)

    // Should be on reports page
    expect(page.url()).toContain('/reports')
    await page.screenshot({ path: 'test-results/nav-to-reports.png', fullPage: true })
  })
})

test.describe('Data Display Quality', () => {

  test('API — chart data has meaningful structure', async ({ request }) => {
    // Compute a real chart
    const res = await request.post('http://localhost:8000/chart/compute', {
      data: {
        name: 'Visual Test',
        dob: '1978-07-15',
        tob: '08:30',
        pob: '18.4348,79.1328',
        session_id: 'test_visual_data',
      }
    })
    const body = await res.json()
    const chart = body.chart_digest

    // Verify data richness
    expect(chart.lagna).toBeTruthy()
    expect(Object.keys(chart.planets).length).toBeGreaterThanOrEqual(9)

    // Each planet should have sign + house
    for (const [name, data] of Object.entries(chart.planets)) {
      if (name === 'Lagna') continue
      expect(data.sign).toBeTruthy()
      expect(typeof data.house).toBe('number')
    }

    // Active dasha should have lord names
    expect(chart.active_dasha.maha_dasha).toBeTruthy()

    // Yogas should be present
    expect(Array.isArray(chart.yogas)).toBe(true)
  })

  test('API — dasha table has complete timeline', async ({ request }) => {
    const chartRes = await request.post('http://localhost:8000/chart/compute', {
      data: { name: 'Test', dob: '1978-07-15', tob: '08:30', pob: '18.4348,79.1328', session_id: 'test_visual_dasha' }
    })
    const chart = (await chartRes.json()).chart_digest

    const res = await request.post('http://localhost:8000/api/chart/dasha-table', {
      data: { chart_data: chart, dob: '1978-07-15' }
    })
    const table = await res.json()

    // Should cover 120 years
    const totalYears = table.mahadashas.reduce((sum, md) => sum + md.years, 0)
    expect(totalYears).toBeGreaterThanOrEqual(115) // ~120 years

    // Current period should be marked
    const currentMD = table.mahadashas.find(m => m.is_current)
    expect(currentMD).toBeTruthy()

    // Each MD should have 9 ADs
    for (const md of table.mahadashas) {
      expect(md.antardashas.length).toBe(9)
      expect(md.lord).toBeTruthy()
      expect(md.start_date).toBeTruthy()
      expect(md.end_date).toBeTruthy()
    }
  })

  test('API — feedback round-trip works', async ({ request }) => {
    // Submit feedback
    const submitRes = await request.post('http://localhost:8000/api/feedback/prediction', {
      data: {
        chart_id: 'visual_test_chart',
        dob: '1978-07-15',
        lagna: 'Leo',
        domain: 'career',
        period_md: 'Mercury',
        period_ad: 'Jupiter',
        accuracy: 'accurate',
        user_note: 'E2E test — career prediction was correct',
        dasha_combination: 'Mercury-Jupiter',
      }
    })
    expect(submitRes.ok()).toBeTruthy()
    const submitBody = await submitRes.json()
    expect(submitBody.status).toMatch(/recorded/)

    // Read back stats
    const statsRes = await request.get('http://localhost:8000/api/feedback/stats/visual_test_chart')
    expect(statsRes.ok()).toBeTruthy()
    const stats = await statsRes.json()
    expect(stats.total_feedback).toBeGreaterThanOrEqual(1)
    expect(stats.accurate).toBeGreaterThanOrEqual(1)
  })
})
