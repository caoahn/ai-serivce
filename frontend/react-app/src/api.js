const API_BASE = import.meta.env.VITE_API_BASE || 'http://127.0.0.1:8000/api';

function getToken() {
  return localStorage.getItem('accessToken');
}

async function request(path, options = {}) {
  const token = getToken();
  const headers = {
    'Content-Type': 'application/json',
    ...(options.headers || {}),
  };
  if (token) headers.Authorization = `Bearer ${token}`;

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    let errorBody = {};
    try {
      errorBody = await response.json();
    } catch {
      errorBody = { detail: response.statusText };
    }
    throw new Error(errorBody.detail || JSON.stringify(errorBody));
  }

  if (response.status === 204) return null;
  return response.json();
}

export const api = {
  health: () => request('/health/'),
  login: (payload) => request('/users/login/', { method: 'POST', body: JSON.stringify(payload) }),
  register: (payload) => request('/users/register/', { method: 'POST', body: JSON.stringify(payload) }),
  me: () => request('/users/me/'),
  products: (params = {}) => request(`/products/?${new URLSearchParams(params)}`),
  product: (id) => request(`/products/${id}/`),
  categories: () => request('/products/categories/'),
  recommendations: (userId) => request(`/products/recommendations/?user_id=${userId}`),
  logBehavior: (payload) => request('/behaviors/log/', { method: 'POST', body: JSON.stringify(payload) }),
  behaviorStats: () => request('/behaviors/stats/'),
  cart: (userId) => request(`/cart/${userId}/`),
  addCartItem: (userId, payload) => request(`/cart/${userId}/items/`, { method: 'POST', body: JSON.stringify(payload) }),
  updateCartItem: (userId, itemId, payload) =>
    request(`/cart/${userId}/items/${itemId}/`, { method: 'PUT', body: JSON.stringify(payload) }),
  removeCartItem: (userId, itemId) => request(`/cart/${userId}/items/${itemId}/`, { method: 'DELETE' }),
  clearCart: (userId) => request(`/cart/${userId}/clear/`, { method: 'DELETE' }),
  createOrder: (payload) => request('/orders/', { method: 'POST', body: JSON.stringify(payload) }),
  orders: (userId) => request(`/orders/user/${userId}/`),
  shippingFee: (province) => request(`/shipping/fee/?province=${encodeURIComponent(province)}`),
  confirmCod: (paymentId) => request(`/payments/${paymentId}/confirm-cod/`, { method: 'PUT' }),
  chat: (payload) => request('/chat/', { method: 'POST', body: JSON.stringify(payload) }),
  chatHistory: (userId) => request(`/chat/history/${userId}/`),
  generateAiData: () => request('/ai/generate-data/', { method: 'POST', body: JSON.stringify({}) }),
  trainAi: (payload = {}) => request('/ai/train/', { method: 'POST', body: JSON.stringify(payload) }),
  evaluateAi: () => request('/ai/evaluate/'),
  predictAction: (payload) => request('/ai/predict-action/', { method: 'POST', body: JSON.stringify(payload) }),
};

export function saveAuth(data) {
  localStorage.setItem('accessToken', data.access);
  localStorage.setItem('refreshToken', data.refresh);
}

export function clearAuth() {
  localStorage.removeItem('accessToken');
  localStorage.removeItem('refreshToken');
}
