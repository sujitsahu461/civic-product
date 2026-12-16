/** Quote every field, including localized dates and spreadsheet-sensitive text. */
export function csvText(rows: unknown[][]): string {
  return rows.map(row => row.map(value => {
    const text = String(value ?? '')
    const prefix = /^\s*[=+\-@]|^[\t\r\n]/.test(text) ? "'" : ''
    return '"' + prefix + text.replaceAll('"', '""') + '"'
  }).join(',')).join('\r\n')
}

export function downloadCsv(rows: unknown[][], name: string) {
  const url = URL.createObjectURL(new Blob([csvText(rows)], { type: 'text/csv;charset=utf-8' }))
  const link = document.createElement('a')
  link.href = url
  link.download = name
  document.body.appendChild(link)
  try {
    link.click()
  } finally {
    link.remove()
    setTimeout(() => URL.revokeObjectURL(url), 1000)
  }
}
