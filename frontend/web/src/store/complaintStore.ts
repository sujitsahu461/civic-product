import type { ComplaintSummary } from '../types/complaint';
import { create } from 'zustand';
import {
  Complaint,
  ComplaintFilterParams,
  SubmitComplaintPayload,
} from '../types/complaint';
import { complaintService } from '../services/complaint.service';

interface ComplaintStore {
  complaints: Complaint[];
  totalCount: number;
  summary?: ComplaintSummary;
  selectedComplaint: Complaint | null;
  notifications: any[];
  unreadNotificationsCount: number;
  isLoading: boolean;
  error: string | null;

  fetchComplaints: (params?: ComplaintFilterParams, silent?: boolean) => Promise<void>;
  fetchComplaintById: (publicId: string) => Promise<Complaint>;
  submitComplaint: (payload: SubmitComplaintPayload) => Promise<Complaint>;
  fetchNotifications: () => Promise<void>;
  markNotificationAsRead: (publicId: string) => Promise<void>;
  markAllNotificationsAsRead: () => Promise<void>;
  clearSelectedComplaint: () => void;
  resetState: () => void;
}

function formatApiError(err: any, fallback: string): string {
  const data = err?.response?.data;
  if (!data) return err?.message || fallback;
  if (typeof data === 'string') return /<(!doctype|html)/i.test(data) ? fallback : data;
  if (typeof data.detail === 'string') return data.detail;
  if (typeof data.message === 'string') return data.message;
  if (data.non_field_errors) {
    return Array.isArray(data.non_field_errors) ? data.non_field_errors.join(', ') : String(data.non_field_errors);
  }
  if (typeof data === 'object') {
    const errorMessages: string[] = [];
    for (const [key, val] of Object.entries(data)) {
      const formattedKey = key.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
      if (Array.isArray(val)) {
        errorMessages.push(`${formattedKey}: ${val.join(', ')}`);
      } else if (typeof val === 'object' && val !== null) {
        const nested = Object.values(val).flat().join(', ');
        errorMessages.push(`${formattedKey}: ${nested}`);
      } else if (typeof val === 'string') {
        errorMessages.push(`${formattedKey}: ${val}`);
      }
    }
    if (errorMessages.length > 0) return errorMessages.join(' | ');
  }
  return err?.message || fallback;
}

// A late response must never repopulate a cleared account or replace newer filters.
let accountVersion = 0;
let listRequest = 0;
let detailRequest = 0;
let notificationRequest = 0;

export const useComplaintStore = create<ComplaintStore>((set) => ({
  complaints: [],
  totalCount: 0,
  selectedComplaint: null,
  notifications: [],
  unreadNotificationsCount: 0,
  isLoading: false,
  error: null,

  clearSelectedComplaint: () => {
    detailRequest++;
    set({ selectedComplaint: null, isLoading: false });
  },
  resetState: () => {
    accountVersion++;
    listRequest++;
    detailRequest++;
    notificationRequest++;
    set({
      complaints: [],
      totalCount: 0,
      summary: undefined,
      selectedComplaint: null,
      notifications: [],
      unreadNotificationsCount: 0,
      isLoading: false,
      error: null,
    });
  },

  fetchComplaints: async (params, silent = false) => {
    const request = ++listRequest;
    if (!silent) set({ isLoading: true, error: null });
    try {
      const data = await complaintService.getComplaints(params);
      if (request !== listRequest) return;
      if (Array.isArray(data)) {
        set({ summary: undefined, complaints: data, totalCount: data.length, isLoading: false });
      } else if (data?.results) {
        set({ summary: data.summary, complaints: data.results, totalCount: data.count || data.results.length, isLoading: false });
      } else {
        set({ summary: undefined, complaints: [], totalCount: 0, isLoading: false });
      }
    } catch (err: any) {
      if (request !== listRequest) return;
      set(silent ? { isLoading: false } : { error: formatApiError(err, 'Failed to fetch complaints'), isLoading: false });
    }
  },

  fetchComplaintById: async (publicId: string) => {
    const request = ++detailRequest;
    set({ isLoading: true, error: null });
    try {
      const data = await complaintService.getComplaintById(publicId);
      if (request === detailRequest) set({ selectedComplaint: data, isLoading: false });
      return data;
    } catch (err: any) {
      if (request === detailRequest) set({ error: formatApiError(err, 'Failed to fetch complaint details'), isLoading: false });
      throw err;
    }
  },

  submitComplaint: async (payload: SubmitComplaintPayload) => {
    const version = accountVersion;
    set({ isLoading: true, error: null });
    try {
      const created = await complaintService.submitComplaint(payload);
      if (version !== accountVersion) return created;
      listRequest++;
      set((state) => ({
        complaints: [created, ...state.complaints.filter(item => item.public_id !== created.public_id)],
        totalCount: state.totalCount + (state.complaints.some(item => item.public_id === created.public_id) ? 0 : 1),
        isLoading: false,
      }));
      return created;
    } catch (err: any) {
      const msg = formatApiError(err, 'Failed to file grievance. Please check your inputs.');
      if (version === accountVersion) set({ error: msg, isLoading: false });
      throw new Error(msg);
    }
  },

  fetchNotifications: async () => {
    try {
      const request = ++notificationRequest;
      const data = await complaintService.getNotifications();
      if (request !== notificationRequest) return;
      set({
        notifications: data.notifications || [],
        unreadNotificationsCount: data.unread_count || 0,
      });
    } catch {
      // Ignore notification fetch failure gracefully
    }
  },

  markNotificationAsRead: async (publicId: string) => {
    try {
      const version = accountVersion;
      await complaintService.markNotificationAsRead(publicId);
      if (version !== accountVersion) return;
      notificationRequest++;
      set((state) => ({
        notifications: state.notifications.map((n) =>
          n.public_id === publicId ? { ...n, is_read: true } : n
        ),
        unreadNotificationsCount: Math.max(0, state.unreadNotificationsCount - 1),
      }));
    } catch {}
  },

  markAllNotificationsAsRead: async () => {
    try {
      const version = accountVersion;
      await complaintService.markAllNotificationsAsRead();
      if (version !== accountVersion) return;
      notificationRequest++;
      set((state) => ({
        notifications: state.notifications.map((n) => ({ ...n, is_read: true })),
        unreadNotificationsCount: 0,
      }));
    } catch {}
  },
}));

export default useComplaintStore;
