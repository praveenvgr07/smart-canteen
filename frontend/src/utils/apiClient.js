export function getApiErrorMessage(error) {
  if (error?.detail) {
    if (typeof error.detail === 'string') return error.detail;
    if (Array.isArray(error.detail)) {
      return error.detail.map((item) => item.msg || item).join(', ');
    }
  }
  return error?.message || 'Unable to reach the backend.';
}

export async function apiRequest(baseUrl, path, options = {}) {
  const normalizedBase = (baseUrl || '').replace(/\/$/, '');
  if (!normalizedBase) throw new Error('API base URL is not configured.');

  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 5000);

  try {
    const response = await fetch(`${normalizedBase}${path}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...(options.headers || {}),
      },
      signal: controller.signal,
    });

    const text = await response.text();
    const data = text ? JSON.parse(text) : null;
    if (!response.ok) {
      const error = new Error(getApiErrorMessage(data));
      error.status = response.status;
      error.detail = data?.detail;
      throw error;
    }
    return data;
  } catch (error) {
    if (error.name === 'AbortError') {
      throw new Error('The backend request timed out.');
    }
    throw error;
  } finally {
    clearTimeout(timer);
  }
}
