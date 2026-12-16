import { beforeEach, expect, it, vi } from 'vitest';
import { files } from './api/storage';
import { deleteDraft, listDrafts, saveDraft } from './drafts';

vi.mock('./api/storage', () => ({ files: { read: vi.fn(), write: vi.fn() } }));
const report = { title: 'Drain blocked', description: 'Outside the school' };
let raw: string | null;

beforeEach(() => {
  raw = null;
  vi.mocked(files.read).mockImplementation(async () => raw);
  vi.mocked(files.write).mockImplementation(async (_, value) => { raw = value; });
});

it('preserves concurrent writes and scopes changes by owner', async () => {
  await Promise.all(['one', 'two'].map(owner => saveDraft(owner, report, 'PENDING', '', 'same')));
  await saveDraft('one', report, 'UNKNOWN', 'check before sending', 'same');
  expect(await listDrafts('one')).toMatchObject([{ state: 'UNKNOWN' }]);
  await deleteDraft('one', 'same');
  expect(await listDrafts('one')).toEqual([]);
  expect(await listDrafts('two')).toMatchObject([{ state: 'PENDING' }]);
});

it('does not overwrite unreadable data', async () => {
  raw = '[{"incomplete":true}]';
  await expect(saveDraft('one', report, 'PENDING', '')).rejects.toThrow();
  expect(raw).toBe('[{"incomplete":true}]');
});

it('recovers after a failed write without losing existing records', async () => {
  await saveDraft('one', report, 'UNKNOWN', '', 'a');
  vi.mocked(files.write).mockRejectedValueOnce(new Error('storage full'));
  await expect(deleteDraft('one', 'a')).rejects.toThrow('storage full');
  await saveDraft('one', report, 'FAILED', '', 'b');
  expect(await listDrafts('one')).toHaveLength(2);
});
