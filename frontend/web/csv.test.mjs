import test from 'node:test'
import assert from 'node:assert/strict'
import { csvText } from './src/services/csv.ts'

test('quotes commas, line breaks, double quotes and hash characters', () => {
  assert.equal(csvText([['Ward #4, East', 'a"b'], ['one\ntwo', null]]),
    '"Ward #4, East","a""b"\r\n"one\ntwo",""')
})

test('exports formula-like user content as text', () => {
  for (const value of ['=1', ' +1', '-1', '@test', '\t1']) {
    assert.equal(csvText([[value]]), '"\'' + value + '"')
  }
})
