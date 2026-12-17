export type ComplaintStatus = 'PENDING' | 'ASSIGNED' | 'IN_PROGRESS' | 'RESOLVED' | 'REJECTED' | 'CLOSED';
// Matches the backend's ComplaintPriority choices (there is no CRITICAL level).
export type ComplaintPriority = 'LOW' | 'MEDIUM' | 'HIGH' | 'URGENT';
export type ComplaintCategory = 
  | 'ROAD' 
  | 'WATER'
  | 'ELECTRICITY' 
  | 'GARBAGE' 
  | 'DRAINAGE' 
  | 'SANITATION' 
  | 'STREET_LIGHT' 
  | 'PARKS' 
  | 'NOISE' 
  | 'OTHER';

export interface ComplaintAttachment {
  public_id: string;
  attachment_type: 'IMAGE' | 'AUDIO' | 'VIDEO';
  attachment_url: string;
  file?: string;
  file_name?: string;
  original_filename?: string;
  file_size: number;
  duration_seconds?: number | null;
  uploaded_at: string;
}

export interface ComplaintImage {
  public_id?: string;
  id?: number;
  image: string;
  image_url?: string;
  caption?: string;
  is_resolution_proof?: boolean;
  uploaded_at: string;
}

export interface ComplaintHistoryActor {
  public_id: string;
  email: string;
  full_name: string;
  phone?: string;
  role: string;
}

export interface ComplaintHistory {
  public_id?: string;
  id?: number;
  actor?: ComplaintHistoryActor | null;
  action?: string;
  old_status?: ComplaintStatus | string;
  new_status?: ComplaintStatus | string;
  status_from?: ComplaintStatus;
  status_to?: ComplaintStatus;
  remarks?: string;
  changed_by_name?: string;
  created_at: string;
}

export interface Complaint {
  public_id: string;
  id?: number | string;
  tracking_code: string;
  title: string;
  description: string;
  category: ComplaintCategory;
  category_display?: string;
  department_id?: number;
  department_name?: string;
  status: ComplaintStatus;
  priority: ComplaintPriority;
  location_address: string;
  latitude?: number | string | null;
  longitude?: number | string | null;
  citizen?: ComplaintHistoryActor | null;
  citizen_name?: string;
  assigned_authority?: ComplaintHistoryActor | null;
  assigned_authority_name?: string | null;
  assigned_officer_id?: number | null;
  assigned_officer_name?: string | null;
  resolution_notes?: string | null;
  resolved_at?: string | null;
  image_count?: number;
  images?: ComplaintImage[];
  attachments?: ComplaintAttachment[];
  /** Public tracking only: true when photos, audio and video were withheld from this viewer. */
  evidence_hidden?: boolean;
  feedback_rating?: number | null;
  feedback_comments?: string | null;
  feedback?: {
    public_id?: string;
    rating: number;
    satisfaction_level?: string;
    resolution_quality?: string;
    timeliness?: string;
    comments: string;
    is_issue_resolved?: boolean;
    citizen_name?: string;
    citizen_email?: string;
    created_at?: string;
  } | null;
  latest_history?: ComplaintHistory | null;
  history?: ComplaintHistory[];
  created_at: string;
  updated_at: string;
}

export interface SubmitComplaintPayload {
  submission_id?: string;
  onProgress?: (percent: number) => void;
  title: string;
  description: string;
  category?: ComplaintCategory;
  priority?: ComplaintPriority;
  location_address: string;
  latitude?: number | null;
  longitude?: number | null;
  images?: File[];
  audio?: File | Blob;
  video?: File;
  audio_duration?: number;
}

export interface ComplaintFilterParams {
  summary?: number;
  q?: string;
  status?: string;
  priority?: string;
  category?: string;
  page?: number;
  page_size?: number;
}

export interface ComplaintSummary {
  total: number;
  pending: number;
  inProgress: number;
  resolved: number;
  closed: number;
  rejected: number;
  urgent: number;
  geocoded: number;
  categories: Record<string, number>;
}
