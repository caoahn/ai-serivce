import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';

import { useAuth } from '../auth/AuthContext';

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [username, setUsername] = useState('demo');
  const [password, setPassword] = useState('Demo1234!');
  const [error, setError] = useState('');

  async function submit(event) {
    event.preventDefault();
    setError('');
    try {
      await login(username, password);
      navigate('/');
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <form className="auth-panel" onSubmit={submit}>
      <span className="eyebrow">Tài khoản khách</span>
      <h1>Đăng nhập</h1>
      <input value={username} onChange={(event) => setUsername(event.target.value)} placeholder="Username" />
      <input
        value={password}
        onChange={(event) => setPassword(event.target.value)}
        placeholder="Password"
        type="password"
      />
      <button className="button primary">Đăng nhập</button>
      <p className="auth-hint">Admin có thể dùng admin / Admin1234! để mở mục AI.</p>
      {error && <div className="notice error">{error}</div>}
      <Link to="/register">Tạo tài khoản mới</Link>
    </form>
  );
}
