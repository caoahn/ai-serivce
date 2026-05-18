import { CreditCard } from 'lucide-react';
import React, { useCallback, useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';

import { api } from '../api';
import { useAuth } from '../auth/AuthContext';
import AuthRequired from '../components/AuthRequired';
import PageHeader from '../components/PageHeader';
import { formatMoney, productFallbackImage } from '../utils/store';

export default function CartPage() {
  const { user } = useAuth();
  const [cart, setCart] = useState(null);
  const navigate = useNavigate();

  const loadCart = useCallback(async () => {
    if (user) setCart(await api.cart(user.id));
  }, [user?.id]);

  useEffect(() => {
    loadCart().catch(console.error);
  }, [loadCart]);

  async function updateItem(item, quantity) {
    if (quantity < 1) {
      await api.removeCartItem(user.id, item.id);
    } else {
      await api.updateCartItem(user.id, item.id, { quantity });
    }
    loadCart();
  }

  async function removeItem(item) {
    await api.removeCartItem(user.id, item.id);
    loadCart();
  }

  if (!user) return <AuthRequired />;

  return (
    <>
      <PageHeader title="Giỏ hàng" subtitle="Kiểm tra số lượng trước khi tạo đơn COD." />
      <div className="table-panel">
        {(cart?.items || []).map((item) => (
          <div className="cart-row" key={item.id}>
            <img
              src={item.product.image_url || productFallbackImage(item.product)}
              alt={item.product.name}
              onError={(event) => {
                event.currentTarget.src = productFallbackImage(item.product);
              }}
            />
            <div>
              <strong>{item.product.name}</strong>
              <small>{formatMoney(item.product.price)}</small>
            </div>
            <div className="quantity-row compact">
              <button onClick={() => updateItem(item, item.quantity - 1)}>-</button>
              <input value={item.quantity} readOnly />
              <button onClick={() => updateItem(item, item.quantity + 1)}>+</button>
            </div>
            <strong>{formatMoney(item.line_total)}</strong>
            <button className="ghost-button" onClick={() => removeItem(item)}>
              Xóa
            </button>
          </div>
        ))}
        {!cart?.items?.length && <div className="empty-state">Giỏ hàng đang trống.</div>}
      </div>
      <div className="checkout-bar">
        <strong>Tổng tiền: {formatMoney(cart?.subtotal)}</strong>
        <button className="button primary" disabled={!cart?.items?.length} onClick={() => navigate('/checkout')}>
          <CreditCard size={18} /> Thanh toán
        </button>
      </div>
    </>
  );
}
