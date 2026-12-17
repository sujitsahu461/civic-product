import axios from 'axios';

const origin = (import.meta.env.VITE_API_URL || '').trim().replace(/\/+$/, '');
const apiBase = origin + '/api/v1';
const api = axios.create({
  baseURL: apiBase,
  timeout: 90000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Intercept requests to attach JWT access token
api.interceptors.request.use(
  (config) => {
    const isPublicAuthRoute =
      config.url?.includes('/auth/login') ||
      config.url?.includes('/auth/register') ||
      config.url?.includes('/auth/captcha') ||
      config.url?.includes('/auth/forgot-password') ||
      config.url?.includes('/auth/reset-password') ||
      config.url?.includes('/auth/refresh');

    if (!isPublicAuthRoute) {
      const token = localStorage.getItem('civicsetu_access_token');
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
    } else if (config.headers?.Authorization) {
      delete config.headers.Authorization;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

let rotating: { token: string; pending: Promise<void> } | undefined;

function rotate(token: string) {
  if (rotating?.token === token) return rotating.pending;
  const pending = axios.post(apiBase + '/auth/refresh/', { refresh: token }, { timeout: 60000 })
    .then(({ data }) => {
      if (localStorage.getItem('civicsetu_refresh_token') !== token || !data.access) {
        throw new Error('Session changed during refresh.');
      }
      localStorage.setItem('civicsetu_access_token', data.access);
      if (data.refresh) localStorage.setItem('civicsetu_refresh_token', data.refresh);
    })
    .finally(() => {
      if (rotating?.token === token) rotating = undefined;
    });
  rotating = { token, pending };
  return pending;
}

// Intercept responses for token refresh or error handling
api.interceptors.response.use(
  (response) => {
    if (typeof response.data === 'string' && /^\s*<(?:!doctype|html)/i.test(response.data)) {
      throw new Error('CivicSetu is starting. Please try again shortly.');
    }
    return response;
  },
  async (error) => {
    const originalRequest = error.config;
    if (!originalRequest) return Promise.reject(error);

    // Extract readable error message from response data if available
    if (error.response?.data) {
      const d = error.response.data;
      if (typeof d === 'string') {
        if (!d.includes('<html') && !d.includes('<!DOCTYPE') && d.length < 250) {
          error.message = d;
        } else {
          error.message = 'A server error occurred while processing your request. Please try again.';
        }
      } else if (d.detail && typeof d.detail === 'string') {
        error.message = d.detail;
      } else if (d.message && typeof d.message === 'string') {
        error.message = d.message;
      } else if (typeof d === 'object') {
        const msgs: string[] = [];
        for (const [k, v] of Object.entries(d)) {
          const text = Array.isArray(v) ? v.join(' ') : String(v);
          const field = k === 'non_field_errors' ? '' : `${k.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())}: `;
          msgs.push(`${field}${text}`);
        }
        if (msgs.length > 0) {
          error.message = msgs.join(' | ');
        }
      }
    }

    // Handle 429 Too Many Requests (rate limiting)
    if (error.response?.status === 429) {
      const retryAfter = error.response.headers?.['retry-after'];
      const waitMsg = retryAfter
        ? `Please wait ${retryAfter} seconds before trying again.`
        : 'Please wait a moment before trying again.';
      const rateLimitError = new Error(
        `Too many requests. ${waitMsg}`
      );
      (rateLimitError as any).response = error.response;
      return Promise.reject(rateLimitError);
    }

    // Handle 401 Unauthorized for token refresh (exclude public login/register/auth endpoints,
    // and logout: a 401 there just means the session already ended)
    const isAuthRoute =
      originalRequest.url?.includes('/auth/login') ||
      originalRequest.url?.includes('/auth/register') ||
      originalRequest.url?.includes('/auth/captcha') ||
      originalRequest.url?.includes('/auth/logout') ||
      originalRequest.url?.includes('/auth/refresh');

    if (error.response?.status === 401 && !originalRequest._retry && !isAuthRoute) {
      originalRequest._retry = true;
      const refreshToken = localStorage.getItem('civicsetu_refresh_token');
      if (refreshToken) {
        try {
          const current = localStorage.getItem('civicsetu_access_token');
          if (originalRequest.headers.Authorization === 'Bearer ' + current) await rotate(refreshToken);
          return api(originalRequest);
        } catch (failure) {
          if (!axios.isAxiosError(failure) || ![400, 401, 403].includes(failure.response?.status ?? 0)
              || localStorage.getItem('civicsetu_refresh_token') !== refreshToken) {
            return Promise.reject(failure);
          }
          localStorage.removeItem('civicsetu_access_token');
          localStorage.removeItem('civicsetu_refresh_token');
          const path = window.location.pathname;
          if (path.includes('/authority')) {
            window.location.href = '/login/authority';
          } else if (path.includes('/superadmin')) {
            window.location.href = '/login/superadmin';
          } else {
            window.location.href = '/login/citizen';
          }
        }
      }
    }
    return Promise.reject(error);
  }
);

export default api;
