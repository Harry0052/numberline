/** Report view model. Wire numbers remain strings to preserve Java decimal precision. */
export function viewOf(comparison, labels) {
  if (!['compatible', 'incompatible', 'unknown'].includes(comparison.verdict)) {
    throw new Error('Unrecognized verdict')
  }
  const arithmetic = comparison.arithmetic;
  const normalized = comparison.normalized;
  return {
    title: labels.title,
    explanation: labels.description,
    verdict: comparison.verdict,
    arithmetic: arithmetic.status === 'not_evaluated'
      ? 'Arithmetic not evaluated: ' + (arithmetic.reason === 'basis_unknown' ? 'required basis is missing.' : 'declared bases are incompatible.')
      : `Normalized values are ${arithmetic.status === 'equal' ? 'equal' : 'different'}: ${normalized.left} and ${normalized.right} (${normalized.unit}).`,
    operands: ['left', 'right'].map(side => ({
      text: comparison.excerpts[side].text,
      bytes: `UTF-8 bytes [${comparison.excerpts[side].start}, ${comparison.excerpts[side].end})`,
      source: labels[side].source,
    })),
    findings: comparison.findings.map(finding => `${finding.ruleId}: ${finding.message}`),
  }
}

export function allowedSource(value) {
  const url = new URL(value)
  if (url.origin !== 'https://data.worldbank.org' || !/^\/indicator\/[A-Z0-9.]+$/.test(url.pathname)
      || url.username || url.password || url.search || url.hash) {
    throw new Error('Unrecognized source link')
  }
  return url.href
}
