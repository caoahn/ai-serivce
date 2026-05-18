import { BrainCircuit, History, Home, LogOut, Package, ShieldCheck, ShoppingCart, User } from 'lucide-react';
import React from 'react';
import { Link, NavLink, Outlet } from 'react-router-dom';

import { useAuth } from '../auth/AuthContext';
import { isAdmin } from '../utils/store';
import ChatWidget from './ChatWidget';

export default function Layout() {
  const { user, logout } = useAuth();
  const admin = isAdmin(user);

  return (
    <div className="app-shell">
      <header className="topbar">
        <Link className="brand" to="/">
          <span className="brand-mark">OC</span>
          <span>
            <strong>Outreach</strong>
            <small>Smart Store</small>
          </span>
        </Link>

        <nav className="nav">
          <NavLink to="/" end>
            <Home size={18} /> Trang chủ
          </NavLink>
          <NavLink to="/products">
            <Package size={18} /> Sản phẩm
          </NavLink>
          <NavLink to="/cart">
            <ShoppingCart size={18} /> Giỏ hàng
          </NavLink>
          <NavLink to="/orders">
            <History size={18} /> Đơn hàng
          </NavLink>
          {admin && (
            <NavLink to="/ai">
              <BrainCircuit size={18} /> AI
            </NavLink>
          )}
        </nav>

        <div className="topbar-actions">
          {user ? (
            <>
              <div className="account-pill">
                {admin ? <ShieldCheck size={17} /> : <User size={17} />}
                <span>{user.username}</span>
              </div>
              <button className="icon-button" onClick={logout} title="Đăng xuất">
                <LogOut size={17} />
              </button>
            </>
          ) : (
            <Link className="button primary" to="/login">
              Đăng nhập
            </Link>
          )}
        </div>
      </header>

      <main className="content">
        <Outlet />
      </main>
      <ChatWidget />
    </div>
  );
}
