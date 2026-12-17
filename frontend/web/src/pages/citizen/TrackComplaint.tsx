import React, { useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { complaintService } from '../../services/complaint.service';
import type { Complaint, ComplaintHistory } from '../../types/complaint';
import useAuthStore from '../../store/authStore';
import feedbackService from '../../services/feedback.service';
import { showToast, useToast } from '../../components/ui/toastEvents';
import Icon from '../../components/ui/Icon';
import { formatDate, formatTimeAgo } from '../../utils/formatters';
import s from './TrackComplaint.module.css';

export const TrackComplaint: React.FC = () => {
  const [params] = useSearchParams();
  const code = params.get('code')?.trim() || '';
  const viewer = useAuthStore(state => state.user?.public_id);
  // Keep results and unsent feedback scoped to one viewer and one complaint.
  return <TrackingSearch key={JSON.stringify([viewer, code])} initialCode={code} />;
};

function TrackingSearch({ initialCode }: { initialCode: string }) {
  const { t, i18n } = useTranslation();
  const [, setSearchParams] = useSearchParams();
  const [selectedComplaint, setComplaint] = useState<Complaint | null>(null);
  const [timeline, setTimeline] = useState<ComplaintHistory[]>([]);
  const [isLoading, setLoading] = useState(false);
  const [retry, setRetry] = useState(0);
  const { error: toastError, success } = useToast();
  // Ratings require sign-in; the API also checks that this citizen filed the complaint.
  const { user, isAuthenticated } = useAuthStore();
  const canRate = isAuthenticated && user?.role === 'CITIZEN' && selectedComplaint?.evidence_hidden === false;

  const [inputCode, setInputCode] = useState(initialCode);
  const [rating, setRating] = useState(5);
  const [feedbackNotes, setFeedbackNotes] = useState('');
  const [feedbackSubmitted, setFeedbackSubmitted] = useState(false);
  const [isSubmittingFeedback, setIsSubmittingFeedback] = useState(false);

  useEffect(() => {
    if (!initialCode) return;
    const controller = new AbortController();
    const { signal } = controller;
    let busy = false;
    let stopped = false;

    async function refresh(first = false) {
      if (busy || stopped || (!first && document.hidden)) return;
      busy = true;
      if (first) setLoading(true);
      try {
        const result = await complaintService.trackComplaint(initialCode, signal);
        if (signal.aborted) return;
        if (result.evidence_hidden) setTimeline([]);
        setComplaint(result);
        setLoading(false);
        const history = await complaintService.getComplaintTimeline(result.public_id, signal).catch(() => []);
        if (!signal.aborted) setTimeline(history);
      } catch (err) {
        if (signal.aborted) return;
        const status = (err as { response?: { status?: number } }).response?.status;
        if (first || status === 404 || status === 403 || status === 401) {
          stopped = true;
          setComplaint(null);
          setTimeline([]);
          showToast(status === 404 ? t('track.noComplaintFound') : `${t('common.error')}. ${t('common.retry')}`, 'error');
        }
      } finally {
        busy = false;
        if (!signal.aborted) setLoading(false);
      }
    }

    void refresh(true);
    const onFocus = () => void refresh();
    const interval = setInterval(onFocus, 15000);
    window.addEventListener('focus', onFocus);
    return () => {
      controller.abort();
      clearInterval(interval);
      window.removeEventListener('focus', onFocus);
    };
  }, [initialCode, retry, t]);

  const handleSubmitSearch = (e: React.FormEvent) => {
    e.preventDefault();
    const code = inputCode.trim();
    if (!code) return;
    if (code === initialCode) setRetry(value => value + 1);
    else setSearchParams({ code });
  };

  const getStepStatus = (stepIndex: number) => {
    if (!selectedComplaint) return 'pending';
    const status = selectedComplaint.status;

    if (status === 'REJECTED') {
      return stepIndex === 0 ? 'completed' : 'rejected';
    }

    if (status === 'RESOLVED' || status === 'CLOSED') return 'completed';
    if (status === 'IN_PROGRESS') {
      if (stepIndex < 2) return 'completed';
      if (stepIndex === 2) return 'active';
      return 'pending';
    }
    if (status === 'ASSIGNED') {
      if (stepIndex < 1) return 'completed';
      if (stepIndex === 1) return 'active';
      return 'pending';
    }
    // PENDING
    if (stepIndex === 0) return 'active';
    return 'pending';
  };

  const steps = [
    {
      title: t('track.stepSubmitted'),
      desc: t('track.stepSubmittedDesc'),
      icon: 'receipt_long',
    },
    {
      title: t('track.stepAssigned'),
      desc: selectedComplaint?.assigned_authority_name
        ? `${t('track.stepAssignedDesc')} (${selectedComplaint.assigned_authority_name})`
        : t('track.stepAssignedDesc'),
      icon: 'badge',
    },
    {
      title: t('track.stepInProgress'),
      desc: selectedComplaint?.status === 'IN_PROGRESS'
        ? t('track.stepInProgressDesc')
        : t('track.stepAwaitingDesc'),
      icon: 'engineering',
    },
    {
      title: t('track.stepResolved'),
      desc: selectedComplaint?.resolution_notes
        ? selectedComplaint.resolution_notes
        : t('track.stepResolvedDesc'),
      icon: 'task_alt',
    },
  ];

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'RESOLVED':
        return <span className={s.statusBadgeResolved}>{t('statuses.RESOLVED')}</span>;
      case 'IN_PROGRESS':
        return <span className={s.statusBadgeProgress}>{t('statuses.IN_PROGRESS')}</span>;
      case 'ASSIGNED':
        return <span className={s.statusBadgeProgress}>{t('statuses.ASSIGNED')}</span>;
      case 'PENDING':
        return <span className={s.statusBadgePending}>{t('statuses.PENDING')}</span>;
      case 'REJECTED':
        return <span className={s.statusBadgeRejected}>{t('statuses.REJECTED')}</span>;
      case 'CLOSED':
        return <span className={s.statusBadgeResolved}>{t('statuses.CLOSED')}</span>;
      default:
        return <span className={s.statusBadgePending}>{status}</span>;
    }
  };

  const handleFeedbackSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedComplaint) return;
    setIsSubmittingFeedback(true);
    try {
      await feedbackService.submitFeedback({
        complaint_public_id: selectedComplaint.public_id,
        rating,
        comments: feedbackNotes,
      });
      success(t('track.feedbackThanks'));
      setFeedbackSubmitted(true);
    } catch (err: any) {
      toastError(err?.message || t('track.feedbackError'));
    } finally {
      setIsSubmittingFeedback(false);
    }
  };

  // Filter attachments by type
  const imageAttachments = [
    ...(selectedComplaint?.attachments?.filter((a) => a.attachment_type === 'IMAGE') || []),
    ...(selectedComplaint?.images?.map((img) => ({
      public_id: img.public_id || String(img.id),
      attachment_type: 'IMAGE' as const,
      attachment_url: img.image,
      file: undefined,
      file_name: 'Photo evidence',
      file_size: 0,
      uploaded_at: img.uploaded_at,
    })) || []),
  ].filter((item, index, items) => {
    const url = item.attachment_url || item.file || '';
    return url && items.findIndex((candidate) => (candidate.attachment_url || candidate.file || '') === url) === index;
  });

  const audioAttachments =
    selectedComplaint?.attachments?.filter((a) => a.attachment_type === 'AUDIO' && (a.attachment_url || a.file)) || [];

  const videoAttachments =
    selectedComplaint?.attachments?.filter((a) => a.attachment_type === 'VIDEO' && (a.attachment_url || a.file)) || [];

  const mediaUrl = (file?: string, fallback?: string) => file || fallback || '';
  const actionLabel = (action?: string) => {
    switch (action) {
      case 'CREATED': return 'Complaint submitted';
      case 'ASSIGNED': return 'Authority assignment';
      case 'STATUS_CHANGED': return 'Status decision';
      case 'RESOLVED': return 'Complaint resolved';
      case 'REJECTED': return 'Complaint rejected';
      case 'REOPENED': return 'Complaint reopened';
      case 'PRIORITY_CHANGED': return 'Priority decision';
      case 'NOTE_ADDED': return 'Authority note';
      case 'IMAGE_ADDED': return 'Evidence added';
      default: return action || 'Complaint update';
    }
  };

  return (
    <div className={s.container}>
      {/* Header */}
      <div className={s.header}>
        <h1 className={s.title}>{t('track.title')}</h1>
        <p className={s.subtitle}>{t('track.subtitle')}</p>
      </div>

      {/* Public Tracking Input Card */}
      <div className={s.searchCard}>
        <form onSubmit={handleSubmitSearch} className={s.searchForm}>
          <div className={s.inputWrap}>
            <Icon name="search" size={20} className={s.searchIcon} />
            <input
              type="text"
              className={s.trackingInput}
              placeholder={t('track.inputPlaceholder')}
              value={inputCode}
              onChange={(e) => setInputCode(e.target.value.toUpperCase())}
              required
            />
          </div>

          <button type="submit" disabled={isLoading} className={s.trackBtn}>
            <Icon name="search" size={17} />
            <span>{isLoading ? t('common.loading') : t('track.trackBtn')}</span>
          </button>
        </form>
      </div>

      {/* Tracking Result View */}
      {selectedComplaint && (
        <div className={s.resultCard}>
          <div className={s.resultTop}>
            <div className={s.codeBox}>
              <span className={s.codeLabel}>{t('common.trackingCode')}</span>
              <span className={s.codeText}>{selectedComplaint.tracking_code}</span>
            </div>

            {getStatusBadge(selectedComplaint.status)}
          </div>

          <div>
            <h2 className={s.complaintTitle}>{selectedComplaint.title}</h2>
            <p className={s.complaintDesc}>{selectedComplaint.description}</p>
          </div>

          {/* Key Metadata Grid */}
          <div className={s.metaGrid}>
            <div className={s.metaItem}>
              <span className={s.metaLabel}>{t('common.category')}</span>
              <span className={s.metaVal}>
                {t(`categories.${selectedComplaint.category}`) || selectedComplaint.category_display || selectedComplaint.category}
              </span>
            </div>

            <div className={s.metaItem}>
              <span className={s.metaLabel}>{t('submit.assignedDept')}</span>
              <span className={s.metaVal}>
                {selectedComplaint.department_name || 'Municipal Office'}
              </span>
            </div>

            <div className={s.metaItem}>
              <span className={s.metaLabel}>{t('common.priority')}</span>
              <span
                className={s.metaVal}
                style={{
                  color:
                    selectedComplaint.priority === 'HIGH' || selectedComplaint.priority === 'URGENT'
                      ? '#912018'
                      : selectedComplaint.priority === 'LOW'
                      ? '#5A4033'
                      : '#B93E0C',
                }}
              >
                {t(`priorities.${selectedComplaint.priority}`) || selectedComplaint.priority}
              </span>
            </div>

            <div className={s.metaItem}>
              <span className={s.metaLabel}>{t('common.created')}</span>
              <span className={s.metaVal}>{formatDate(selectedComplaint.created_at, i18n.language)}</span>
            </div>
          </div>

          {/* Evidence is only shared with the citizen who filed it and municipal staff */}
          {selectedComplaint.evidence_hidden && (
            <p style={{ margin: '0 0 16px 0', fontSize: 13, color: 'var(--cz-secondary-text, #64748b)' }}>
              {t('track.evidenceHidden', 'Descriptions, notes and evidence are restricted to the account that filed this report and authorized staff.')}{' '}
              {!isAuthenticated && (
                <Link to="/login/citizen" style={{ color: '#16a34a', fontWeight: 700 }}>
                  {t('track.signInToSeeEvidence', 'Sign in to see them')}
                </Link>
              )}
            </p>
          )}

          {/* Multimedia Evidence Section */}
          {(imageAttachments.length > 0 || audioAttachments.length > 0 || videoAttachments.length > 0) && (
            <div className={s.evidenceSection}>
              <h3 className={s.evidenceHeading}>
                <Icon name="attachment" size={20} />
                <span>{t('submit.evidenceSection')}</span>
              </h3>

              {/* Photos */}
              {imageAttachments.length > 0 && (
                <div className="mb-4">
                  <div className="text-xs font-bold text-gray-700 uppercase tracking-wide mb-2">
                    {t('submit.photosTitle')} ({imageAttachments.length})
                  </div>
                  <div className={s.photosGrid}>
                    {imageAttachments.map((img, i) => (
                      <a
                        key={img.public_id || i}
                        href={mediaUrl(img.attachment_url, img.file)}
                        target="_blank"
                        rel="noopener noreferrer"
                        title={t('track.viewPhoto')}
                      >
                        <img
                          src={mediaUrl(img.attachment_url, img.file)}
                          alt={`Evidence ${i + 1}`}
                          className={s.photoThumb}
                        />
                      </a>
                    ))}
                  </div>
                </div>
              )}

              {/* Audio Recordings */}
              {audioAttachments.length > 0 && (
                <div className="mb-4">
                  <div className="text-xs font-bold text-gray-700 uppercase tracking-wide mb-2">
                    {t('submit.audioTitle')} ({audioAttachments.length})
                  </div>
                  {audioAttachments.map((audio, i) => (
                    <div key={audio.public_id || i} className={s.audioBlock}>
                      <div className={s.audioHeader}>
                        <Icon name="mic" size={16} />
                        <span>{audio.file_name || audio.original_filename || t('media.audioPlayback')}</span>
                        {audio.duration_seconds && (
                          <span className="text-gray-400 font-mono text-xs ml-auto">
                            {audio.duration_seconds}s
                          </span>
                        )}
                      </div>
                      <audio controls src={mediaUrl(audio.attachment_url, audio.file)} className={s.audioPlayer} />
                    </div>
                  ))}
                </div>
              )}

              {/* Video Evidence */}
              {videoAttachments.length > 0 && (
                <div className="mb-4">
                  <div className="text-xs font-bold text-gray-700 uppercase tracking-wide mb-2">
                    {t('submit.videoTitle')} ({videoAttachments.length})
                  </div>
                  {videoAttachments.map((vid, i) => (
                    <div key={vid.public_id || i} className={s.videoBlock}>
                      <video controls src={mediaUrl(vid.attachment_url, vid.file)} className={s.videoPlayer} />
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Vertical Timeline */}
          <div className={s.timelineSection}>
            <h3 className={s.timelineTitle}>{t('track.timelineTitle')}</h3>

            <div className={s.timelineTrack}>
              {steps.map((st, index) => {
                const stepState = getStepStatus(index);
                const isCompleted = stepState === 'completed';
                const isActive = stepState === 'active';
                const isRejected = stepState === 'rejected';

                let circleClass = s.stepCirclePending;
                if (isCompleted) circleClass = s.stepCircleCompleted;
                if (isActive) circleClass = s.stepCircleActive;
                if (isRejected) circleClass = s.stepCircleRejected;

                return (
                  <div
                    key={st.title}
                    className={`${s.timelineStep} ${isCompleted ? s.timelineStepCompleted : ''}`}
                  >
                    <div className={`${s.stepCircle} ${circleClass}`}>
                      <Icon
                        name={isCompleted ? 'check' : isRejected ? 'close' : st.icon}
                        size={18}
                      />
                    </div>

                    <div className={s.stepContent}>
                      <div className={s.stepTitleRow}>
                        <span className={`${s.stepName} ${isActive ? s.stepNameActive : ''}`}>
                          {st.title}
                        </span>
                        {index === 0 && (
                          <span className={s.stepTime}>{formatTimeAgo(selectedComplaint.created_at, i18n.language)}</span>
                        )}
                        {index === 3 && selectedComplaint.resolved_at && (
                          <span className={s.stepTime}>{formatDate(selectedComplaint.resolved_at, i18n.language)}</span>
                        )}
                      </div>

                      <p className={s.stepDesc}>{st.desc}</p>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Complete authority decision history */}
          {timeline.length > 0 && (
            <div className={s.timelineSection}>
              <h3 className={s.timelineTitle}>Complete activity timeline</h3>
              <div className={s.activityTimeline}>
                {timeline.map((entry, index) => (
                  <div key={entry.public_id || `${entry.created_at}-${index}`} className={s.activityItem}>
                    <div className={s.activityMarker}>
                      <Icon name="history" size={16} />
                    </div>
                    <div className={s.activityContent}>
                      <div className={s.stepTitleRow}>
                        <span className={s.stepName}>{actionLabel(entry.action)}</span>
                        <span className={s.stepTime}>{formatDate(entry.created_at, i18n.language)}</span>
                      </div>
                      <p className={s.stepDesc}>
                        {entry.remarks || (selectedComplaint.evidence_hidden ? 'Remarks are private.' : 'No additional remarks were recorded.')}
                      </p>
                      {(entry.old_status || entry.new_status) && (
                        <div className={s.activityChange}>
                          {entry.old_status || '—'} <span aria-hidden="true">→</span> {entry.new_status || '—'}
                        </div>
                      )}
                      {entry.actor?.full_name && (
                        <span className={s.activityActor}>Recorded by {entry.actor.full_name}</span>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Citizen Feedback Form (When Resolved) */}
          {['RESOLVED', 'CLOSED'].includes(selectedComplaint.status) && !selectedComplaint.feedback && !feedbackSubmitted && (
            <div className={s.feedbackCard}>
              <h4 className={s.feedbackTitle}>{t('track.rateTitle')}</h4>
              <p style={{ margin: 0, fontSize: 13, color: 'var(--cs-text-muted)' }}>
                {t('track.rateDesc')}
              </p>

              {!canRate ? (
                <p style={{ margin: 0, fontSize: 13.5, color: 'var(--cz-secondary-text, #64748b)' }}>
                  {t('track.signInToRate', 'Only the citizen who filed this complaint can rate it.')}{' '}
                  {!isAuthenticated && <Link to="/login/citizen" style={{ color: '#16a34a', fontWeight: 700 }}>
                    {t('track.signInToRateLink', 'Sign in to rate')}
                  </Link>}
                </p>
              ) : (
              <form onSubmit={handleFeedbackSubmit} style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
                <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
                  {[1, 2, 3, 4, 5].map((star) => (
                    <button
                      key={star}
                      type="button"
                      onClick={() => setRating(star)}
                      style={{
                        background: 'none',
                        border: 'none',
                        cursor: 'pointer',
                        color: star <= rating ? '#F4C430' : '#DCCDB5',
                        fontSize: 22,
                        padding: 2,
                      }}
                    >
                      ★
                    </button>
                  ))}
                  <span style={{ fontSize: 12.5, fontWeight: 700, color: '#3B2418', marginLeft: 6 }}>
                    {rating} / 5
                  </span>
                </div>

                <textarea
                  className={s.trackingInput}
                  rows={2}
                  style={{ fontFamily: 'inherit', fontWeight: 'normal', fontSize: 13.5 }}
                  placeholder={t('track.feedbackPlaceholder')}
                  value={feedbackNotes}
                  onChange={(e) => setFeedbackNotes(e.target.value)}
                />

                <button
                  type="submit"
                  disabled={isSubmittingFeedback}
                  className={s.trackBtn}
                  style={{ alignSelf: 'flex-start' }}
                >
                  <Icon name="star" size={16} />
                  <span>{isSubmittingFeedback ? t('common.submitting') : t('track.submitFeedback')}</span>
                </button>
              </form>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default TrackComplaint;
