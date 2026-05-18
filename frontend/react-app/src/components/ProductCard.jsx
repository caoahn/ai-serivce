import { Eye, ShoppingCart } from 'lucide-react';
import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';

import { api } from '../api';
import { useAuth } from '../auth/AuthContext';
import { formatMoney, productFallbackImage } from '../utils/store';

export default function ProductCard({ product }) {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [adding, setAdding] = useState(false);
  const [notice, setNotice] = useState('');

  async function trackAndOpen() {
    if (user) {
      await api
        .logBehavior({
          user_id: user.id,
          product_id: product.id,
          action: 'click',
          timestamp: new Date().toISOString(),
        })
        .catch(console.error);
    }
    navigate(`/products/${product.id}`);
  }

  async function quickAdd() {
    if (!user) {
      navigate('/login');
      return;
    }

    setAdding(true);
    setNotice('');
    try {
      await api.addCartItem(user.id, { product_id: product.id, quantity: 1 });
      setNotice('Đã thêm vào giỏ');
    } catch (error) {
      setNotice(error.message);
    } finally {
      setAdding(false);
    }
  }

  return (
    <article className="product-card">
      <button className="image-button" onClick={trackAndOpen} aria-label={`Xem ${product.name}`}>
        <img
          src={product.image_url || productFallbackImage(product)}
          alt={product.name}
          onError={(event) => {
            event.currentTarget.src = productFallbackImage(product);
          }}
        />
      </button>
      <div className="product-card-body">
        <small>
          {product.category?.name || 'Sản phẩm'} · {product.brand || 'Outreach'}
        </small>
        <Link to={`/products/${product.id}`}>
          <h3>{product.name}</h3>
        </Link>
        <p>{product.description || 'Sản phẩm phù hợp cho nhu cầu mua sắm hằng ngày.'}</p>
        <div className="product-card-footer">
          <strong>{formatMoney(product.price)}</strong>
          <span>Còn {product.inventory?.available_quantity ?? 0}</span>
        </div>
        <div className="product-card-actions">
          <button className="button secondary" onClick={trackAndOpen}>
            <Eye size={17} /> Xem
          </button>
          <button className="button primary" onClick={quickAdd} disabled={adding}>
            <ShoppingCart size={17} /> {adding ? 'Đang thêm' : 'Thêm'}
          </button>
        </div>
        {notice && <div className="mini-notice">{notice}</div>}
      </div>
    </article>
  );
}
