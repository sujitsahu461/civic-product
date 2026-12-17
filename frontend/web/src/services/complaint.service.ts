import api from './api';
import {
  Complaint,
  ComplaintFilterParams,
  ComplaintHistory,
  SubmitComplaintPayload,
} from '../types/complaint';

export const complaintService = {
  async getComplaints(params?: ComplaintFilterParams): Promise<any> {
    const res = await api.get('/complaints/', { params });
    return res.data;
  },

  async getComplaintById(publicId: string): Promise<Complaint> {
    const res = await api.get<Complaint>(`/complaints/${publicId}/`);
    return res.data;
  },

  async trackComplaint(code: string, signal?: AbortSignal): Promise<Complaint> {
    const cleanCode = code.trim().toUpperCase();
    const res = await api.get<Complaint>(`/complaints/track/${encodeURIComponent(cleanCode)}/`, { signal, timeout: 60000 });
    if (!res.data?.tracking_code) throw new Error('Tracking is temporarily unavailable.');
    return res.data;
  },

  async getComplaintTimeline(publicId: string, signal?: AbortSignal): Promise<ComplaintHistory[]> {
    const res = await api.get<ComplaintHistory[]>(`/complaints/${publicId}/timeline/`, { signal, timeout: 45000 });
    return res.data;
  },

  async submitComplaint(payload: SubmitComplaintPayload): Promise<Complaint> {
    const formData = new FormData();
    if (payload.submission_id) formData.append('submission_id', payload.submission_id);
    formData.append('title', payload.title);
    formData.append('description', payload.description);
    if (payload.category) formData.append('category', payload.category);
    formData.append('location_address', payload.location_address);
    if (payload.priority) formData.append('priority', payload.priority);
    if (payload.latitude != null) formData.append('latitude', String(payload.latitude));
    if (payload.longitude != null) formData.append('longitude', String(payload.longitude));

    if (payload.images && payload.images.length > 0) {
      payload.images.forEach((img) => {
        formData.append('images', img);
      });
    }

    if (payload.audio) {
      if (payload.audio.size > 10 * 1024 * 1024) throw new Error('Choose audio of 10 MB or less.');
      const extension = payload.audio.type.includes('mp4') ? 'm4a' : payload.audio.type.includes('ogg') ? 'ogg' : 'webm';
      formData.append('audio', payload.audio, payload.audio instanceof File ? payload.audio.name : 'recording.' + extension);
    }

    if (payload.video) {
      formData.append('video', payload.video);
    }

    if (payload.audio_duration != null) {
      formData.append('audio_duration', String(payload.audio_duration));
    }

    const res = await api.post<Complaint>('/complaints/create/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress: ({ loaded, total }) => {
        if (total) payload.onProgress?.(Math.floor(100 * loaded / total));
      },
    });
    if (!res.data?.tracking_code || !res.data.public_id) {
      throw new Error('No receipt received. Retry this unchanged report to retrieve the tracking code.');
    }
    return res.data;
  },

  async uploadAttachment(
    publicId: string,
    file: File | Blob,
    attachmentType: 'IMAGE' | 'AUDIO' | 'VIDEO',
    durationSeconds?: number
  ): Promise<any> {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('attachment_type', attachmentType);
    if (durationSeconds != null) {
      formData.append('duration_seconds', String(durationSeconds));
    }
    const res = await api.post(`/complaints/${publicId}/attachments/`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return res.data;
  },

  async uploadImage(publicId: string, imageFile: File, caption = ''): Promise<any> {
    const formData = new FormData();
    formData.append('image', imageFile);
    if (caption) formData.append('caption', caption);
    const res = await api.post(`/complaints/${publicId}/images/`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return res.data;
  },

  async updateStatus(publicId: string, status: string, remarks = ''): Promise<Complaint> {
    const res = await api.post<Complaint>(`/complaints/${publicId}/status/`, {
      status,
      remarks,
    });
    return res.data;
  },

  async getNotifications(): Promise<{ unread_count: number; notifications: any[] }> {
    const res = await api.get('/notifications/');
    return res.data;
  },

  async markNotificationAsRead(publicId: string): Promise<any> {
    const res = await api.post(`/notifications/${publicId}/mark-read/`);
    return res.data;
  },

  async markAllNotificationsAsRead(): Promise<any> {
    const res = await api.post('/notifications/mark-all-read/');
    return res.data;
  },
};

export default complaintService;
