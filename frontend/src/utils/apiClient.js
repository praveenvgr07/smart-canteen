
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

  if (!normalizedBase) {
    throw new Error('API base URL is not configured.');
  }

  // Allow sufficient time for Render cold starts and API processing.
  const { timeoutMs = 60000, ...fetchOptions } = options;

  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);

  try {
    const response = await fetch(`${normalizedBase}${path}`, {
      ...fetchOptions,
      headers: {
        'Content-Type': 'application/json',
        ...(fetchOptions.headers || {}),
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
      throw new Error('The backend request timed out. Please try again.');
    }

    throw error;

  } finally {
    clearTimeout(timer);
  }
}
