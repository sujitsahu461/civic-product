import { describe, expect, it, vi } from 'vitest';
import { createClient } from './client';
import { endpoints } from './endpoints';

vi.mock('react-native', () => ({ Platform: { OS: 'android' } }));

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
