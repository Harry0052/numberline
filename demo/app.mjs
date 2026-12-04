import {allowedSource, viewOf} from './view.mjs'

const byId = id => document.getElementById(id)
const status = byId('status')
const selector = byId('examples')
const element = (tag, value) => {
  const node = document.createElement(tag)
  node.textContent = value
  return node
}

function display(view) {
  byId('result-title').textContent = view.title
  byId('explanation').textContent = view.explanation
  byId('verdict').dataset.verdict = view.verdict
  byId('verdict').textContent = view.verdict
  byId('arithmetic').textContent = view.arithmetic
  byId('operands').replaceChildren(...view.operands.map((operand, index) => {
    const block = element('div', '')
    block.className = 'operand'
    const source = element('a', 'World Bank indicator ↗')
    source.href = allowedSource(operand.source)
    block.append(element('h4', index ? 'Right side' : 'Left side'),
      element('p', operand.text), element('p', operand.bytes), source)
    return block
  }))
  byId('findings').replaceChildren(...view.findings.map(finding => element('li', finding)))
  status.textContent = `${view.title}: ${view.verdict}.`
}

async function read(relativeUrl) {
  const response = await fetch(relativeUrl)
  if (!response.ok) throw new Error('Report not found')
  return response.json()
}

try {
  const [report, labels] = await Promise.all([read('report.json'), read('examples.json')])
  if (report.schemaVersion !== '1') throw new Error('Unsupported report schema')
  const views = report.comparisons.map(comparison => viewOf(comparison, labels[comparison.id]))
  selector.replaceChildren(...report.comparisons.map((comparison, index) => {
    const option = element('option', labels[comparison.id].title)
    option.value = String(index)
    return option
  }))
  selector.addEventListener('change', () => display(views[Number(selector.value)]))
  display(views[0])
  const featured = report.comparisons.find(item => item.id === 'WDI-01')
  const currency = featured && featured.findings.find(item => item.ruleId === 'NL-CURRENCY')
  const engine = byId('engine-verdict')
  if (engine && currency) {
    engine.textContent = `${featured.verdict} · ${currency.ruleId}. ${currency.message}`
  }
  byId('desk').hidden = false
} catch {
  status.textContent = 'The report could not be loaded. Try reloading or open the machine report below.'
}
