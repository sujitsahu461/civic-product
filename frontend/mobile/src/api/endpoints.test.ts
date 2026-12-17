import { describe, expect, it, vi } from 'vitest';
import { createClient } from './client';
import { endpoints } from './endpoints';

vi.mock('react-native', () => ({ Platform: { OS: 'android' } }));
vi.mock('expo-file-system', () => ({
  File: class extends Blob {
    exists: boolean;
    constructor(uri: string) {
      super([uri]);
      this.exists = !uri.endsWith('missing.jpg');
    }
  },
}));

function setup(body: string) {
  const send = vi.fn(async (_url: RequestInfo | URL, _init?: RequestInit) => new Response(body));
  const api = endpoints(createClient({
    baseUrl: 'https://test.invalid',
    getTokens: () => ({ access: 'saved', refresh: 'refresh' }),
    setTokens: () => {},
    fetchImpl: send,
  }));
  return { api, send };
}

const report = { title: 'Broken streetlight', description: 'Light has stopped working', location_address: 'Test street', category: 'STREET_LIGHT', latitude: 0, longitude: 0 };
describe('Complaint submission', () => {
  it.each([true, false])('sends readable evidence for guest=%s', async guest => {
    const { api, send } = setup('{"tracking_code":"CMP-TEST"}');
    const file = (name: string, type: string) => ({ uri: 'file:///cache/' + name, name, type });
    const photos = [file('one.jpg', 'image/jpeg'), file('two.png', 'image/png')];
    const audio = file('voice.m4a', 'audio/mp4');
    const video = file('video.mp4', 'video/mp4');
    await api.createComplaint({ ...report, photos, audio, video }, guest);
    const form = send.mock.calls[0][1]?.body as FormData;
    const parts = [...form.getAll('images'), form.get('audio'), form.get('video')] as File[];
    expect(await Promise.all(parts.map(part => part.text()))).toEqual([...photos, audio, video].map(f => f.uri));
    expect(send).toHaveBeenCalledTimes(1);
  });
  it('keeps a missing photo out of the network error and retry flow', async () => {
    const { api, send } = setup('{}');
    const photos = [{ uri: 'file:///missing.jpg', name: 'missing.jpg', type: 'image/jpeg' }];
    await expect(api.createComplaint({ ...report, photos }, true)).rejects.toThrow(/Cannot read the photo/);
    expect(send).not.toHaveBeenCalled();
  });
  it.each([true, false])('submits a manual address and preserves guest choice (%s)', async guest => {
    const { api, send } = setup('{"tracking_code":"CMP-TEST"}');
    expect((await api.createComplaint(report, guest)).tracking_code).toBe('CMP-TEST');
    const [url, opts] = send.mock.calls[0];
    expect(url).toBe('https://test.invalid/api/v1/complaints/create/');
    expect(opts?.method).toBe('POST');
    expect(new Headers(opts?.headers).get('Authorization')).toBe(guest ? null : 'Bearer saved');
    const form = opts?.body as FormData;
    for (const [k, v] of Object.entries(report)) expect(form.get(k)).toBe(String(v));
  });
  it('keeps the submission identifier when retrying a draft', async () => {
    const { api, send } = setup('{"tracking_code":"CMP-TEST"}');
    const payload = { ...report, submission_id: '41815324-c265-4017-8499-92864b6cda98' };
    await api.createComplaint(payload);
    expect((send.mock.calls[0][1]?.body as FormData).get('submission_id')).toBe(payload.submission_id);
  });
  it('does not claim success for a server startup page', async () => {
    const { api, send } = setup('<html>Starting</html>');
    await expect(api.createComplaint(report)).rejects.toMatchObject({ status: 503 });
    expect(send).toHaveBeenCalledTimes(1);
  });
  it('requires a tracking code and does not repeat an uncertain submission', async () => {
    const { api, send } = setup('{}');
    await expect(api.createComplaint(report)).rejects.toThrow(/tracking code/);
    expect(send).toHaveBeenCalledTimes(1);
  });
  it('normalizes a tracking code pasted from a message', async () => {
    const { api, send } = setup('{}');
    await api.track(' cmp-test ');
    expect(send.mock.calls[0][0]).toBe('https://test.invalid/api/v1/complaints/track/CMP-TEST/');
  });
});
