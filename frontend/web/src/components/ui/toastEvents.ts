export type ToastType = 'success' | 'error' | 'warning' | 'info';

export interface ToastItem {
  id: number;
  message: string;
  type: ToastType;
}

let toastDispatcher: ((message: string, type?: ToastType) => void) | null = null;

export const showToast = (message: string, type: ToastType = 'info') => {
  if (toastDispatcher) {
    toastDispatcher(message, type);
  }
};

export const useToast = () => {
  return {
    showToast: (message: string, type: ToastType = 'info') => showToast(message, type),
    toast: (message: string, type: ToastType = 'info') => showToast(message, type),
    success: (message: string) => showToast(message, 'success'),
    error: (message: string) => showToast(message, 'error'),
    warning: (message: string) => showToast(message, 'warning'),
    info: (message: string) => showToast(message, 'info'),
  };
};

export function setToastDispatcher(dispatcher: typeof toastDispatcher) {
  toastDispatcher = dispatcher;
}
