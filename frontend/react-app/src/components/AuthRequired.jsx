import React from 'react';
import { Link } from 'react-router-dom';

export default function AuthRequired({ message = 'Vui lòng đăng nhập để tiếp tục.' }) {
  return (
    <div className="empty-state">
      <p>{message}</p>
      <Link className="button primary" to="/login">
        Đăng nhập
      </Link>
    </div>
  );
}
