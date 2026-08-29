import axios from 'axios';

// Automatically detect production Vercel environment variable or fallback to local proxy
const RAW_URL = import.meta.env.VITE_API_URL || '';
const BACKEND_URL = RAW_URL.endsWith('/') ? RAW_URL.slice(0, -1) : RAW_URL;
const API_BASE = BACKEND_URL ? `${BACKEND_URL}/api` : '/api';

export const api = {
  reserves: {
    getAll: () => axios.get(`${API_BASE}/reserves`),
    getHeatmap: () => axios.get(`${API_BASE}/reserves/heatmap`),
    getById: (id) => axios.get(`${API_BASE}/reserves/${id}`),
  },
  production: {
    getToday: () => axios.get(`${API_BASE}/production/today`),
    getHistory: (days = 90) => axios.get(`${API_BASE}/production/history?days=${days}`),
    getForecast: () => axios.post(`${API_BASE}/production/forecast`),
    getEquipment: () => axios.get(`${API_BASE}/production/equipment`),
  },
  alerts: {
    getAll: () => axios.get(`${API_BASE}/alerts`),
    getRiskScore: () => axios.get(`${API_BASE}/alerts/risk-score`),
  },
  recommendations: {
    getAll: () => axios.get(`${API_BASE}/recommendations`),
    whatIf: (scenario) => axios.post(`${API_BASE}/recommendations/whatif`, scenario),
  },
  directML: {
    predictReserves: (features) => axios.post(BACKEND_URL ? `${BACKEND_URL}/predict-reserves` : `/predict-reserves`, features),
    predictShortfall: (features) => axios.post(BACKEND_URL ? `${BACKEND_URL}/predict-shortfall` : `/predict-shortfall`, features),
    recommendActions: (params) => axios.post(BACKEND_URL ? `${BACKEND_URL}/recommend-actions` : `/recommend-actions`, params),
  }
};

export const connectAlertWebSocket = (onMessage) => {
  let wsUrl = '';
  if (BACKEND_URL) {
    const wsProto = BACKEND_URL.startsWith('https') ? 'wss:' : 'ws:';
    const host = BACKEND_URL.replace(/^https?:\/\//, '');
    wsUrl = `${wsProto}//${host}/ws`;
  } else {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    wsUrl = `${protocol}//${window.location.host}/ws`;
  }

  try {
    const ws = new WebSocket(wsUrl);
    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        onMessage(data);
      } catch (e) {
        console.error('WebSocket message parsing error', e);
      }
    };
    return ws;
  } catch (err) {
    console.warn('WebSocket connection fallback:', err);
    return { close: () => {} };
  }
};
