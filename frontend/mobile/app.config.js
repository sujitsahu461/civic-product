// EAS phone and store builds must never silently use the emulator's backend.
module.exports = ({ config }) => {
  if (process.env.CIVICSETU_REQUIRE_HTTPS === '1') {
    const base = process.env.EXPO_PUBLIC_CIVICSETU_API_URL?.trim();
    const error = 'Set EXPO_PUBLIC_CIVICSETU_API_URL to the hosted HTTPS base URL without /api/v1, credentials, query or fragment.';
    let url;
    try {
      url = new URL(base);
    } catch {
      throw new Error(error);
    }
    if (
      url.protocol !== 'https:' || url.username || url.password || url.search || url.hash ||
      /^(localhost|127\..*|10\.0\.2\.2|\[::1\])$/i.test(url.hostname) ||
      /\/api\/v1\/*$/i.test(url.pathname)
    ) throw new Error(error);
  }
  return config;
};
