import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';

import { api } from '../api';

export default function RegisterPage() {
  const navigate = useNavigate();
  const [form, setForm] = useState({ username: '', email: '', password: '', first_name: '', last_name: '', phone: '' });
  const [error, setError] = useState('');

  async function submit(event) {
    event.preventDefault();
    setError('');
    try {
      await api.register(form);
      navigate('/login');
    } catch (err) {
      setError(err.message);
    }
  }

  const labels = {
    username: 'Username',
    email: 'Email',
    password: 'Password',
    first_name: 'Tên',
    last_name: 'Họ',
    phone: 'Số điện thoại',
  };

  return (
    <form className="auth-panel" onSubmit={submit}>
      <span className="eyebrow">Khách hàng mới</span>
      <h1>Tạo tài khoản</h1>
      {Object.keys(form).map((key) => (
        <input
          key={key}
          value={form[key]}
          onChange={(event) => setForm({ ...form, [key]: event.target.value })}
          placeholder={labels[key]}
          type={key === 'password' ? 'password' : 'text'}
        />
      ))}
      <button className="button primary">Đăng ký</button>
      {error && <div className="notice error">{error}</div>}
      <Link to="/login">Đã có tài khoản</Link>
    </form>
  );
}
