import axios from "axios";

const baseURL = import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1";

export const api = axios.create({ baseURL, withCredentials: false });

const TOKEN_KEY = "recruit.tokens";

export function getTokens() {
  try { return JSON.parse(localStorage.getItem(TOKEN_KEY)) || null; } catch { return null; }
}
export function setTokens(t) { localStorage.setItem(TOKEN_KEY, JSON.stringify(t)); }
export function clearTokens() { localStorage.removeItem(TOKEN_KEY); }

api.interceptors.request.use((cfg) => {
  const t = getTokens();
  if (t?.access_token) cfg.headers.Authorization = `Bearer ${t.access_token}`;
  return cfg;
});

let refreshing = null;
api.interceptors.response.use(
  (r) => r,
  async (err) => {
    const orig = err.config || {};
    if (err.response?.status === 401 && !orig._retry) {
      orig._retry = true;
      try {
        refreshing = refreshing || api.post("/auth/refresh", { refresh_token: getTokens()?.refresh_token });
        const { data } = await refreshing;
        setTokens({ access_token: data.access_token, refresh_token: data.refresh_token });
        refreshing = null;
        orig.headers.Authorization = `Bearer ${data.access_token}`;
        return api(orig);
      } catch (e) {
        refreshing = null;
        clearTokens();
        if (typeof window !== "undefined") window.location.href = "/login";
      }
    }
    return Promise.reject(err);
  }
);
