import { Search, ShoppingCart } from 'lucide-react';
import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';

import { api } from '../api';
import { useAuth } from '../auth/AuthContext';
import Metric from '../components/Metric';
import ProductGrid from '../components/ProductGrid';
import { asArray, formatMoney, productFallbackImage } from '../utils/store';

export default function HomePage() {
  const { user } = useAuth();
  const [recommended, setRecommended] = useState([]);
  const [featured, setFeatured] = useState([]);
  const [stats, setStats] = useState(null);

  useEffect(() => {
    api.recommendations(user?.id || 1).then((items) => setRecommended(asArray(items))).catch(console.error);
    api.products({}).then((items) => setFeatured(asArray(items).slice(0, 8))).catch(console.error);
    api.behaviorStats().then(setStats).catch(() => setStats(null));
  }, [user?.id]);

  const heroProducts = featured.slice(0, 2);

  return (
    <>
      <section className="store-hero">
        <div className="hero-copy">
          <span className="eyebrow">E-commerce có tư vấn AI</span>
          <h1>Outreach Smart Store</h1>
          <p>
            Mua sắm như một cửa hàng thật: xem sản phẩm, thêm vào giỏ, đặt COD và trò chuyện với trợ lý bán hàng
            ở góc màn hình để nhận gợi ý phù hợp.
          </p>
          <div className="hero-actions">
            <Link className="button primary" to="/products">
              <Search size={17} /> Xem sản phẩm
            </Link>
            <Link className="button secondary" to="/cart">
              <ShoppingCart size={17} /> Giỏ hàng
            </Link>
          </div>
        </div>

        <div className="hero-showcase">
          {heroProducts.map((product) => (
            <article className="hero-product" key={product.id}>
              <img
                src={product.image_url || productFallbackImage(product)}
                alt={product.name}
                onError={(event) => {
                  event.currentTarget.src = productFallbackImage(product);
                }}
              />
              <div>
                <strong>{product.name}</strong>
                <span>{formatMoney(product.price)}</span>
              </div>
            </article>
          ))}
        </div>
      </section>

      <section className="trust-strip">
        <Metric label="Sản phẩm nổi bật" value={featured.length || recommended.length} />
        <Metric label="Hành vi AI đã học" value={stats?.total_behaviors ?? 0} />
        <Metric label="Người dùng mô phỏng" value={stats?.total_users ?? 0} />
      </section>

      <section className="section-band">
        <div className="section-title">
          <div>
            <span className="eyebrow">Dành cho bạn</span>
            <h2>Sản phẩm gợi ý</h2>
          </div>
          <Link to="/products">Xem tất cả</Link>
        </div>
        <ProductGrid products={recommended} />
      </section>

      <section className="section-band">
        <div className="section-title">
          <div>
            <span className="eyebrow">Cửa hàng</span>
            <h2>Sản phẩm mới</h2>
          </div>
        </div>
        <ProductGrid products={featured} />
      </section>
    </>
  );
}
