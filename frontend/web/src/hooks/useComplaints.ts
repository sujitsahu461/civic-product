import { useEffect } from 'react';
import useComplaintStore from '../store/complaintStore';

export function useComplaints(params?: Record<string, any>) {
  const { complaints, selectedComplaint, isLoading, error, fetchComplaints, fetchComplaintById, submitComplaint } = useComplaintStore();

  const query = JSON.stringify(params);
  useEffect(() => {
    fetchComplaints(query ? JSON.parse(query) : undefined);
  }, [fetchComplaints, query]);

  return {
    complaints,
    selectedComplaint,
    isLoading,
    error,
    refetch: () => fetchComplaints(params),
    fetchComplaintById,
    submitComplaint,
  };
}

export default useComplaints;
