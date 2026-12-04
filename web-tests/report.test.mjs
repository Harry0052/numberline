import {execFileSync} from 'node:child_process'
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import test from 'node:test'
import {allowedSource, viewOf} from '../demo/view.mjs'

const read = name => JSON.parse(readFileSync(new URL(`../target/site/${name}.json`, import.meta.url)))
const report = read('report')
const labels = read('examples')
const finding = read('finding')
const egypt = JSON.parse(readFileSync(new URL('../examples/wdi/egypt.json', import.meta.url)))
const passage = readFileSync(new URL('../target/site/passage.md', import.meta.url))
const page = readFileSync(new URL('../target/site/index.html', import.meta.url), 'utf8')

function shownPercent(start, end) {
  const script = `
from decimal import Decimal, ROUND_HALF_UP, localcontext
start = Decimal(${JSON.stringify(start)})
end = Decimal(${JSON.stringify(end)})
with localcontext() as ctx:
    ctx.prec = 60
    exact = (end - start) / start * Decimal(100)
print(format(exact.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP), "f"))
`
  return execFileSync('python3', ['-c', script], {encoding: 'utf8'}).trim()
}

test('Java generates the real-data verdicts and valid UTF-8 spans', () => {
  assert.deepEqual(report.comparisons.map(entry => entry.verdict), [
    'incompatible', 'compatible', 'incompatible', 'incompatible',
    'incompatible', 'incompatible', 'unknown',
  ])
  assert.deepEqual(report.comparisons.map(entry => entry.issueClasses), [
    ['incompatible_currency'],
    [],
    ['incompatible_currency'],
    ['incompatible_period'],
    ['incompatible_numerator', 'incompatible_denominator'],
    ['incompatible_unit', 'incompatible_period'],
    ['unknown_missing_denominator'],
  ])
  for (const {excerpts} of report.comparisons) {
    for (const {start, end, text} of Object.values(excerpts)) {
      assert.equal(passage.subarray(start, end).toString('utf8'), text)
    }
  }
})

test('view renders normalized precision and distinguishes unknown from a disagreement', () => {
  const views = report.comparisons.map(entry => viewOf(entry, labels[entry.id]))
  assert.equal(views[0].arithmetic, 'Arithmetic not evaluated: declared bases are incompatible.')
  assert.match(views[0].findings[0], /^NL-CURRENCY:/)
  assert.match(views[1].arithmetic, /Normalized values are equal: 0\./)
  assert.equal(views[6].arithmetic, 'Arithmetic not evaluated: required basis is missing.')
  assert.ok(views[4].findings.some(item => item.startsWith('NL-DENOMINATOR:')))
})

test('first-screen finding matches the pinned Egypt cells and the Java verdict', () => {
  const usd = egypt.series['NY.GDP.MKTP.CD'].values
  const lcu = egypt.series['NY.GDP.MKTP.CN'].values
  const rate = egypt.series['PA.NUS.FCRF'].values
  assert.equal(finding.changes['NY.GDP.MKTP.CD'].shownPercent, shownPercent(usd['2022'], usd['2023']))
  assert.equal(finding.changes['NY.GDP.MKTP.CN'].shownPercent, shownPercent(lcu['2022'], lcu['2023']))
  assert.equal(finding.changes['PA.NUS.FCRF'].shownPercent, shownPercent(rate['2022'], rate['2023']))
  assert.equal(finding.changes['NY.GDP.MKTP.CD'].shownPercent, '-16.95')
  assert.equal(finding.changes['NY.GDP.MKTP.CN'].shownPercent, '29.49')
  assert.equal(finding.changes['PA.NUS.FCRF'].shownPercent, '59.84')
  assert.equal(finding.gapPercentagePoints.shown, '46.44')
  assert.equal(finding.exchangeRateApplied, false)
  assert.equal(page.includes('−16.95%'), true)
  assert.equal(page.includes('+29.49%'), true)
  assert.equal(page.includes('+59.84%'), true)
  assert.equal(page.includes('incompatible · NL-CURRENCY.'), true)
  assert.equal(page.includes('<!--VERDICT-->'), false)
  assert.equal(page.includes('<!--FINDING-->'), false)
  const featured = report.comparisons[0]
  assert.equal(featured.id, 'WDI-01')
  assert.equal(featured.verdict, 'incompatible')
  assert.deepEqual(featured.issueClasses, ['incompatible_currency'])
  assert.equal(featured.arithmetic.status, 'not_evaluated')
})

test('the built page uses relative links so GitHub Pages can serve /numberline/', () => {
  for (const name of ['index.html', 'style.css', 'app.mjs', 'view.mjs']) {
    const text = readFileSync(new URL(`../target/site/${name}`, import.meta.url), 'utf8')
    assert.equal(/(?:href|src)=["']\//.test(text), false, name)
  }
})

test('source links stay on known World Bank indicator pages', () => {
  assert.equal(allowedSource('https://data.worldbank.org/indicator/SP.POP.TOTL'),
    'https://data.worldbank.org/indicator/SP.POP.TOTL')
  assert.equal(allowedSource('https://data.worldbank.org/indicator/PA.NUS.FCRF'),
    'https://data.worldbank.org/indicator/PA.NUS.FCRF')
  for (const url of ['javascript:alert(1)', 'https://data.worldbank.org.example.org/indicator/SP.POP.TOTL',
    'https://data.worldbank.org/redirect?next=example.org']) {
    assert.throws(() => allowedSource(url))
  }
})
