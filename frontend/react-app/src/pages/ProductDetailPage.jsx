import { ShoppingCart } from 'lucide-react';
import React, { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';

import { api } from '../api';
import { useAuth } from '../auth/AuthContext';
import { formatMoney, productFallbackImage } from '../utils/store';

export default function ProductDetailPage() {
  const { id } = useParams();
  const { user } = useAuth();
  const [product, setProduct] = useState(null);
  const [quantity, setQuantity] = useState(1);
  const [message, setMessage] = useState('');

  useEffect(() => {
    api.product(id).then((data) => {
      setProduct(data);
      if (user) {
        api
          .logBehavior({
            user_id: user.id,
            product_id: data.id,
            action: 'view',
            timestamp: new Date().toISOString(),
          })
          .catch(console.error);
      }
    });
  }, [id, user?.id]);

  async function addToCart() {
    if (!user) {
      setMessage('Bạn cần đăng nhập trước khi thêm vào giỏ.');
      return;
    }

    await api.addCartItem(user.id, { product_id: product.id, quantity });
    setMessage('Đã thêm sản phẩm vào giỏ hàng.');
  }

  if (!product) return <div className="empty-state">Đang tải chi tiết sản phẩm...</div>;

  return (
    <section className="detail-layout">
      <img
        className="detail-image"
        src={product.image_url || productFallbackImage(product)}
        alt={product.name}
        onError={(event) => {
          event.currentTarget.src = productFallbackImage(product);
        }}
      />
      <div className="detail-panel">
        <small>
          {product.category?.name || 'Sản phẩm'} · {product.brand || 'Outreach'}
        </small>
        <h1>{product.name}</h1>
        <p>{product.description}</p>
        <strong className="price">{formatMoney(product.price)}</strong>
        <div className="stock-line">Còn {product.inventory?.available_quantity ?? 0} sản phẩm</div>
        <div className="quantity-row">
          <button onClick={() => setQuantity(Math.max(1, quantity - 1))}>-</button>
          <input value={quantity} onChange={(event) => setQuantity(Number(event.target.value) || 1)} />
          <button onClick={() => setQuantity(quantity + 1)}>+</button>
        </div>
        <button className="button primary" onClick={addToCart}>
          <ShoppingCart size={18} /> Thêm vào giỏ
        </button>
        <Link className="button secondary" to="/products">
          Tiếp tục mua sắm
        </Link>
        {message && <div className="notice">{message}</div>}
      </div>
    </section>
  );
}
