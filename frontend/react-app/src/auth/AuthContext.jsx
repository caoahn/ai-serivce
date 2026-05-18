import React, { createContext, useContext, useMemo, useState } from 'react';

import { api, clearAuth, saveAuth } from '../api';

const AuthContext = createContext(null);

function readStoredUser() {
  const raw = localStorage.getItem('user');
  if (!raw) return null;

  try {
    return JSON.parse(raw);
  } catch {
    localStorage.removeItem('user');
    clearAuth();
    return null;
  }
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(readStoredUser);

  async function login(username, password) {
    const token = await api.login({ username, password });
    saveAuth(token);
    const profile = await api.me();
    localStorage.setItem('user', JSON.stringify(profile));
    setUser(profile);
  }

  function logout() {
    clearAuth();
    localStorage.removeItem('user');
    setUser(null);
  }

  const value = useMemo(() => ({ user, login, logout, setUser }), [user]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  return useContext(AuthContext);
}
