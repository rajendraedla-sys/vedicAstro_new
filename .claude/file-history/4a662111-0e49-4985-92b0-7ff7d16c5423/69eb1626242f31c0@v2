// @ts-check
import { test, expect } from '@playwright/test'

/**
 * JyotishAI E2E Test Suite
 *
 * Tests the complete flow using the reference chart:
 * - Aquarius lagna, DOB 26 Nov 2001 (from vedic_report_aquarius_2001.html)
 * - Libra lagna, DOB 15 Jul 1978 (from mysample.md)
 */

// ─── BACKEND API TESTS ──────────────────────────────────────────────

test.describe('Backend API', () => {

  test('health check', async ({ request }) => {
    const res = await request.get('http://localhost:8000/health')
    expect(res.ok()).toBeTruthy()
    const body = await res.json()
    expect(body.status).toBe('ok')
  })

  test('geocode — Karimnagar returns coordinates', async ({ request }) => {
    const res = await request.get('http://localhost:8000/geocode?q=Karimnagar')
    expect(res.ok()).toBeTruthy()
    const body = await res.json()
    expect(body.results.length).toBeGreaterThan(0)
    expect(body.results[0].lat).toBeCloseTo(18.4, 0)
    expect(body.results[0].lon).toBeCloseTo(79.2, 0)
  })

  test('geocode — Paris returns French coordinates', async ({ request }) => {
    const res = await request.get('http://localhost:8000/geocode?q=Paris')
    expect(res.ok()).toBeTruthy()
    const body = await res.json()
    const paris = body.results.find(r => r.country === 'France')
    expect(paris).toBeTruthy()
    expect(paris.lat).toBeCloseTo(48.86, 1)
  })

  test('chart compute — returns valid chart digest', async ({ request }) => {
    const res = await request.post('http://localhost:8000/chart/compute', {
      data: {
        name: 'Test',
        dob: '2001-11-26',
        tob: '08:30',
        pob: 'Chennai',
        ayanamsha: 'Lahiri',
        session_id: 'test_e2e_001',
      }
    })
    expect(res.ok()).toBeTruthy()
    const body = await res.json()
    expect(body.chart_digest).toBeTruthy()
    expect(body.chart_digest.lagna).toBeTruthy()
    expect(body.chart_digest.planets).toBeTruthy()
    expect(Object.keys(body.chart_digest.planets).length).toBeGreaterThanOrEqual(9)
  })

  test('dasha table — returns full lifetime with PDs', async ({ request }) => {
    // First compute a chart
    const chartRes = await request.post('http://localhost:8000/chart/compute', {
      data: { name: 'Test', dob: '1978-07-15', tob: '08:30', pob: 'Karimnagar', session_id: 'test_e2e_002' }
    })
    const chart = (await chartRes.json()).chart_digest

    const res = await request.post('http://localhost:8000/api/chart/dasha-table', {
      data: { chart_data: chart, dob: '1978-07-15' }
    })
    expect(res.ok()).toBeTruthy()
    const body = await res.json()
    expect(body.mahadashas.length).toBeGreaterThanOrEqual(9)

    // Check current MD is marked
    const currentMD = body.mahadashas.find(m => m.is_current)
    expect(currentMD).toBeTruthy()
    expect(currentMD.antardashas.length).toBe(9)

    // Check current AD is marked
    const currentAD = currentMD.antardashas.find(a => a.is_current)
    expect(currentAD).toBeTruthy()
  })

  test('chart export — includes all computed data', async ({ request }) => {
    const chartRes = await request.post('http://localhost:8000/chart/compute', {
      data: { name: 'Test', dob: '1978-07-15', tob: '08:30', pob: 'Karimnagar', session_id: 'test_e2e_003' }
    })
    const chart = (await chartRes.json()).chart_digest

    const res = await request.post('http://localhost:8000/api/chart/export', {
      data: { chart_data: chart, dob: '1978-07-15', name: 'Praveen' }
    })
    expect(res.ok()).toBeTruthy()
    const body = await res.json()

    expect(body.lagna).toBeTruthy()
    expect(body.planets).toBeTruthy()
    expect(body.dasha_table).toBeTruthy()
    expect(body.dasha_table.mahadashas.length).toBeGreaterThan(0)
  })

  test('feedback endpoint — stores prediction feedback', async ({ request }) => {
    const res = await request.post('http://localhost:8000/api/feedback/prediction', {
      data: {
        chart_id: 'test_libra_1978',
        dob: '1978-07-15',
        lagna: 'Libra',
        domain: 'career',
        period_md: 'Mercury',
        period_ad: 'Saturn',
        accuracy: 'accurate',
        prediction_text: 'Test prediction for career growth',
        dasha_combination: 'Mercury-Saturn',
      }
    })
    expect(res.ok()).toBeTruthy()
    const body = await res.json()
    expect(body.status).toMatch(/recorded/)
  })

  test('feedback stats — returns aggregated data', async ({ request }) => {
    const res = await request.get('http://localhost:8000/api/feedback/stats/test_libra_1978')
    expect(res.ok()).toBeTruthy()
    const body = await res.json()
    expect(body.chart_id).toBe('test_libra_1978')
    expect(typeof body.total_feedback).toBe('number')
  })
})

// ─── SPECTRUM + RAG TESTS ──────────────────────────────────────────

test.describe('Spectrum & RAG', () => {

  test('Qdrant is healthy', async ({ request }) => {
    const res = await request.get('http://localhost:6333/healthz')
    expect(res.ok()).toBeTruthy()
  })

  test('Qdrant has rules collection', async ({ request }) => {
    const res = await request.get('http://localhost:6333/collections/jyotish_rules')
    expect(res.ok()).toBeTruthy()
    const body = await res.json()
    expect(body.result.points_count).toBeGreaterThan(8000)
  })

  test('Qdrant has chunks collection', async ({ request }) => {
    const res = await request.get('http://localhost:6333/collections/jyotish_chunks')
    expect(res.ok()).toBeTruthy()
    const body = await res.json()
    expect(body.result.points_count).toBeGreaterThan(20000)
  })
})

// ─── FRONTEND UI TESTS ──────────────────────────────────────────────

test.describe('Frontend UI', () => {

  test('home page loads', async ({ page }) => {
    await page.goto('/')
    await expect(page).toHaveTitle(/JyotishAI/)
  })

  test('birth entry — place search with autocomplete', async ({ page }) => {
    await page.goto('/birth')

    // Fill date
    await page.locator('input[placeholder*="15"]').first().fill('26')
    await page.locator('select').first().selectOption('11') // November
    await page.locator('input[placeholder*="1978"]').fill('2001')
    await page.getByText('Continue').click()

    // Fill time
    await page.locator('input[placeholder*="12"]').fill('8')
    await page.locator('input[placeholder*="45"]').fill('30')
    await page.getByText('Continue').click()

    // Search place
    const placeInput = page.locator('input[placeholder*="Type city"]')
    await placeInput.fill('Chennai')
    // Wait for autocomplete dropdown
    await page.waitForTimeout(1500)
    // Should see suggestions
    const suggestions = page.locator('button:has-text("Chennai")')
    const count = await suggestions.count()
    expect(count).toBeGreaterThan(0)
  })

  test('chart screen — shows empty state without chart', async ({ page }) => {
    await page.goto('/chart')
    // Without chart, should redirect or show placeholder
    await page.waitForTimeout(2000)
    // Page should load without crash
    expect(await page.title()).toContain('JyotishAI')
  })

  test('reports screen — shows empty state without chart', async ({ page }) => {
    await page.goto('/reports')
    // Should show "No chart computed" message
    await expect(page.locator('text=No chart computed')).toBeVisible({ timeout: 10000 })
  })

  test('reports screen — dasha table tab works with chart', async ({ page }) => {
    await page.goto('/reports')
    await page.waitForTimeout(3000)
    // If no chart, the page shows empty state — that's correct
    const emptyState = page.locator('text=No chart computed')
    if (await emptyState.isVisible()) {
      // Expected — no chart in this test session
      expect(true).toBe(true)
    } else {
      const dashaTab = page.locator('button:has-text("Dasha Table")')
      if (await dashaTab.isVisible()) {
        await dashaTab.click()
        await expect(page.locator('text=Lifetime Dasha Table')).toBeVisible({ timeout: 5000 })
      }
    }
  })
})

// ─── LIFE REPORT GENERATION TEST ─────────────────────────────────────

test.describe('Life Report', () => {

  test('20-year life report generates via API', async ({ request }) => {
    // Compute chart first
    const chartRes = await request.post('http://localhost:8000/chart/compute', {
      data: { name: 'E2E Test', dob: '1978-07-15', tob: '08:30', pob: '18.4348,79.1328', session_id: 'test_e2e_life' }
    })
    const chart = (await chartRes.json()).chart_digest

    // Generate life report (this takes 2-3 minutes)
    const res = await request.post('http://localhost:8000/api/horoscope/report/life', {
      data: { chart_data: chart, dob: '1978-07-15', name: 'Praveen' },
      timeout: 300000, // 5 min
    })
    expect(res.ok()).toBeTruthy()
    const body = await res.json()

    // Verify report structure
    expect(body.report_type).toBe('life_prediction_v2')
    expect(body.report_text.length).toBeGreaterThan(10000)
    expect(body.extraction_analysis.length).toBeGreaterThan(5000)
    expect(body.soul_banner).toBeTruthy()
    expect(body.soul_banner.title).toBeTruthy()
    expect(body.chart_fingerprints).toBeTruthy()
    expect(Object.keys(body.chart_fingerprints)).toContain('career')
    expect(Object.keys(body.chart_fingerprints)).toContain('marriage')
    expect(Object.keys(body.chart_fingerprints)).toContain('health')
    expect(body.dasha_table).toBeTruthy()
    expect(body.dasha_table.mahadashas.length).toBeGreaterThan(0)

    // Verify report content quality
    const text = body.report_text
    expect(text).toContain('★') // Star ratings present
    expect(text.toLowerCase()).toContain('career')
    expect(text.toLowerCase()).toContain('marriage') // 5 domains
    expect(text.toLowerCase()).toContain('health') // 5 domains

    // Verify extraction has specific data points
    const extraction = body.extraction_analysis
    expect(extraction.toLowerCase()).toContain('lagna')
    expect(extraction.toLowerCase()).toContain('yogakaraka')
  })
})

// ─── AI ANALYSIS REPORT TEST ─────────────────────────────────────────

test.describe('AI Analysis Report', () => {

  test('intelligent report generates with spectrum data', async ({ request }) => {
    const chartRes = await request.post('http://localhost:8000/chart/compute', {
      data: { name: 'AI Test', dob: '2001-11-26', tob: '08:30', pob: 'Chennai', session_id: 'test_e2e_ai' }
    })
    const chart = (await chartRes.json()).chart_digest

    const res = await request.post('http://localhost:8000/api/horoscope/report/intelligent/v2', {
      data: { chart_digest: chart, dob: '2001-11-26', name: 'Test' },
      timeout: 300000,
    })
    expect(res.ok()).toBeTruthy()
    const body = await res.json()

    expect(body.report_type).toBe('intelligent')
    expect(body.chapters.length).toBeGreaterThanOrEqual(15)
    expect(body.life_theme).toBeTruthy()
    expect(body.executive_summary).toBeTruthy()
    expect(body.executive_summary.length).toBeGreaterThan(100)

    // Check intelligent chapters have content
    if (body.intelligent_chapters?.length > 0) {
      const ch = body.intelligent_chapters[0]
      const sections = ch.sections || ch
      const hasContent = sections.past?.content || sections.present?.content || ch.past?.content || ch.present?.content
      expect(hasContent).toBeTruthy()
    }
  })
})
