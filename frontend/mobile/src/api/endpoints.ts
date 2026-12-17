import { Platform } from 'react-native';
import { File } from 'expo-file-system';
import type { Client } from './client';
import type {
  Captcha, ComplaintDetail, ComplaintSummary, HistoryEntry, NewComplaint, Notification, Page, Status, Tokens, User,
} from './types';

/** Server-side search and filters for the complaint list (a citizen only ever sees their own complaints). */
export type ComplaintFilter = { q?: string; status?: Status; category?: string };

async function appendFile(form: FormData, field: string, file?: { uri: string; name: string; type: string }) {
  if (!file) return;
  const kind = field === 'images' ? 'photo' : field;
  const limit = field === 'images' ? 5 : field === 'audio' ? 10 : 25;
  try {
    if (Platform.OS === 'web') {
      const response = await fetch(file.uri);
      if (!response.ok) throw new Error();
      form.append(field, await response.blob(), file.name);
    } else {
      const local = new File(file.uri);
      if (!local.exists || !local.size) throw new Error();
      if (local.size > limit * 1024 * 1024) throw new RangeError();
      if ('getParts' in form && typeof XMLHttpRequest !== 'undefined') {
        // React Native XHR needs enumerable URI and MIME properties.
        form.append(field, { uri: local.uri, type: local.type || file.type, name: local.name || file.name } as unknown as Blob);
      } else {
        form.append(field, local, file.name);
      }
    }
  } catch (err) {
    if (err instanceof RangeError) throw new Error(`Choose a ${kind} of ${limit} MB or less in Proof.`);
    throw new Error(`Cannot read the ${kind}. Go back to Proof and attach it again. Your report has not been sent.`);
  }
}

export function endpoints(c: Client) {
  const r = c.request;
  return {
    captcha: () => r<Captcha>('/auth/captcha/', { auth: false }),
    login: (email: string, password: string, captcha_key: string, captcha_code: string) =>
      r<{ user: User; tokens: Tokens }>('/auth/login/', {
        method: 'POST', auth: false, body: { email, password, captcha_key, captcha_code },
      }),
    register: (p: { email: string; password: string; full_name: string; phone?: string }) =>
      r<{ user: User; tokens: Tokens }>('/auth/register/', {
        method: 'POST', auth: false, body: { ...p, phone: p.phone || null },
      }),
    logout: (refresh: string) => r<void>('/auth/logout/', { method: 'POST', body: { refresh }, noRefresh: true }),
    forgotPassword: (email: string) =>
      r<{ detail: string }>('/auth/forgot-password/', { method: 'POST', auth: false, body: { email } }),
    me: () => r<User>('/auth/me/'),
    updateProfile: (p: Partial<Pick<User, 'full_name' | 'phone' | 'bio' | 'address'>>) =>
      r<User>('/users/profile/update/', { method: 'PATCH', body: p }),
    changePassword: (old_password: string, new_password: string, confirm_password: string) =>
      r<{ detail: string }>('/users/change-password/', { method: 'POST', body: { old_password, new_password, confirm_password } }),

    complaints: (page = 1, filter: ComplaintFilter = {}, summary = false) =>
      r<Page<ComplaintSummary>>('/complaints/', { query: { page, summary: summary ? 1 : undefined, q: filter.q || undefined, status: filter.status, category: filter.category } }),
    complaint: (id: string) => r<ComplaintDetail>(`/complaints/${id}/`),
    timeline: (id: string) => r<HistoryEntry[]>(`/complaints/${id}/timeline/`),
    track: (code: string) => r<ComplaintDetail>(`/complaints/track/${encodeURIComponent(code.trim().toUpperCase())}/`),
    createComplaint: async (n: NewComplaint, guest = false, progress?: (percent: number) => void) => {
      const form = new FormData();
      if (n.submission_id) form.append('submission_id', n.submission_id);
      form.append('title', n.title);
      form.append('description', n.description);
      if (n.category) form.append('category', n.category);
      if (n.priority) form.append('priority', n.priority);
      if (n.location_address) form.append('location_address', n.location_address);
      if (n.latitude != null) form.append('latitude', String(n.latitude));
      if (n.longitude != null) form.append('longitude', String(n.longitude));
      for (const p of n.photos ?? []) await appendFile(form, 'images', p);
      await appendFile(form, 'audio', n.audio);
      await appendFile(form, 'video', n.video);
      if (n.audio_duration != null) form.append('audio_duration', String(n.audio_duration));
      const result = await r<ComplaintDetail>('/complaints/create/', { method: 'POST', form, auth: !guest, progress });
      if (!result?.tracking_code) throw new Error('No tracking code received. Check your reports before retrying.');
      return result;
    },
    submitFeedback: (complaint_public_id: string, rating: number, comments: string, is_issue_resolved: boolean) =>
      r<unknown>('/feedback/submit/', {
        method: 'POST', body: { complaint_public_id, rating, comments, is_issue_resolved },
      }),

    notifications: () => r<{ unread_count: number; notifications: Notification[] }>('/notifications/'),
    markRead: (id: string) => r<unknown>(`/notifications/${id}/mark-read/`, { method: 'POST' }),
    markAllRead: () => r<unknown>('/notifications/mark-all-read/', { method: 'POST' }),
  };
}

export type Api = ReturnType<typeof endpoints>;
