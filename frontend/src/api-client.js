export function resolveApiBase(value = '', useVercelProxy = false) {
  if (useVercelProxy || !value.trim()) return '';
  const url = new URL(value.trim());
  if (!['http:', 'https:'].includes(url.protocol) || url.username || url.password || url.search || url.hash) {
    throw new Error('The API URL must be an HTTP or HTTPS address without credentials, a query, or a fragment.');
  }
  return url.origin + url.pathname.replace(/\/+$/, '').replace(/\/api$/, '');
}

export function createApiClient({baseUrl = '', getToken = () => '', fetchImpl = fetch}) {
  return async function api(path, options = {}) {
    const token = getToken();
    const headers = new Headers(options.headers);
    if (options.body && !(options.body instanceof FormData) && !headers.has('Content-Type')) {
      headers.set('Content-Type', 'application/json');
    }
    if (token) headers.set('Authorization', `Bearer ${token}`);
    let response;
    try {
      response = await fetchImpl(baseUrl + '/api' + path, {...options, headers, cache: 'no-store'});
    } catch {
      throw new Error('Cannot reach the server. Check your connection and try again.');
    }
    if (!response.ok) {
      let error;
      try { error = await response.json(); } catch {}
      const detail = error?.detail;
      throw new Error(typeof detail === 'string' ? detail : Array.isArray(detail) ? detail.map(item => item.msg).join('; ') :
        response.status >= 500 ? 'The server is temporarily unavailable or starting up. Please try again shortly.' : `Request failed (${response.status})`);
    }
    if (response.headers.get('Content-Type')?.includes('text/html')) {
      throw new Error('The API request reached a web page. Check the API URL or deploy the latest Vercel routing configuration.');
    }
    return response;
  };
}
