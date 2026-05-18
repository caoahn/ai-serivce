import { Search } from 'lucide-react';
import React, { useEffect, useState } from 'react';

import { api } from '../api';
import PageHeader from '../components/PageHeader';
import ProductGrid from '../components/ProductGrid';
import { asArray } from '../utils/store';

export default function ProductsPage() {
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [query, setQuery] = useState('');
  const [category, setCategory] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.categories().then((items) => setCategories(asArray(items))).catch(console.error);
  }, []);

  useEffect(() => {
    setLoading(true);
    api
      .products({ q: query, category })
      .then((items) => setProducts(asArray(items)))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, [query, category]);

  return (
    <>
      <PageHeader
        title="Sản phẩm"
        subtitle="Tìm kiếm, lọc danh mục và chọn món hàng phù hợp với nhu cầu của khách."
      />
      <div className="toolbar">
        <label className="search-box">
          <Search size={18} />
          <input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Tìm sản phẩm" />
        </label>
        <select value={category} onChange={(event) => setCategory(event.target.value)}>
          <option value="">Tất cả danh mục</option>
          {categories.map((item) => (
            <option key={item.id} value={item.id}>
              {item.name}
            </option>
          ))}
        </select>
      </div>
      {loading ? <div className="empty-state">Đang tải sản phẩm...</div> : <ProductGrid products={products} />}
    </>
  );
}
