import { useEffect, useState } from "react";
import { api, getTokens, setTokens, clearTokens } from "../api/client.js";

const useAuth = () => {
  const [user, setUser] = useState(null);
  const [ready, setReady] = useState(false);

  const load = async () => {
    if (!getTokens()) { setReady(true); return; }
    try {
      const { data } = await api.get("/auth/me");
      setUser(data);
    } catch {
      setUser(null);
    } finally { setReady(true); }
  };

  useEffect(() => { load(); }, []);

  const login = async (email, password) => {
  const { data } = await api.post("/auth/login", { email, password });
  setTokens({
    access_token: data.access_token,
    refresh_token: data.refresh_token,
  });

  await load();

  return await api.get("/auth/me").then((response) => response.data);
};

  const register = async (payload) => {
    const { data } = await api.post("/auth/register", payload);
    await login(payload.email, payload.password);
    return data;
  };

  const logout = () => { clearTokens(); setUser(null); window.location.href = "/login"; };

  return { user, ready, login, register, logout, reload: load };
};

export default useAuth;
