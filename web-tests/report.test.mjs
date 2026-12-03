import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import test from 'node:test'
import {allowedSource, viewOf} from '../demo/view.mjs'

const read = name => JSON.parse(readFileSync(new URL(`../target/site/${name}.json`, import.meta.url)))
const report = read('report')
const labels = read('examples')
const passage = readFileSync(new URL('../target/site/passage.md', import.meta.url))

test('Java generates six expected real-data verdicts and valid UTF-8 spans', () => {
  assert.deepEqual(report.comparisons.map(entry => entry.verdict),
    ['compatible', 'incompatible', 'incompatible', 'incompatible', 'incompatible', 'unknown'])
  assert.deepEqual(report.comparisons.map(entry => entry.issueClasses), [
    [], ['incompatible_currency'], ['incompatible_period'],
    ['incompatible_numerator', 'incompatible_denominator'],
    ['incompatible_unit', 'incompatible_period'], ['unknown_missing_denominator']
  ])
  for (const {excerpts} of report.comparisons) {
    for (const {start, end, text} of Object.values(excerpts)) {
      assert.equal(passage.subarray(start, end).toString('utf8'), text)
    }
  }
})

test('view renders normalized precision and distinguishes unknown from a disagreement', () => {
  const views = report.comparisons.map(entry => viewOf(entry, labels[entry.id]))
  assert.match(views[0].arithmetic, /Normalized values are equal: 0\./)
  assert.equal(views[1].arithmetic, 'Arithmetic not evaluated: declared bases are incompatible.')
  assert.equal(views[5].arithmetic, 'Arithmetic not evaluated: required basis is missing.')
  assert.ok(views[3].findings.some(item => item.startsWith('NL-DENOMINATOR:')))
})

test('source links stay on known World Bank indicator pages', () => {
  assert.equal(allowedSource('https://data.worldbank.org/indicator/SP.POP.TOTL'),
    'https://data.worldbank.org/indicator/SP.POP.TOTL')
  for (const url of ['javascript:alert(1)', 'https://data.worldbank.org.example.org/indicator/SP.POP.TOTL',
    'https://data.worldbank.org/redirect?next=example.org']) {
    assert.throws(() => allowedSource(url))
  }
})
