import React, { useEffect, useState } from 'react';

import { api } from '../api';
import { useAuth } from '../auth/AuthContext';
import AuthRequired from '../components/AuthRequired';
import PageHeader from '../components/PageHeader';
import { formatMoney } from '../utils/store';

export default function OrdersPage() {
  const { user } = useAuth();
  const [orders, setOrders] = useState([]);

  useEffect(() => {
    if (user) api.orders(user.id).then(setOrders).catch(console.error);
  }, [user?.id]);

  if (!user) return <AuthRequired />;

  return (
    <>
      <PageHeader title="Đơn hàng" subtitle="Theo dõi các đơn đã tạo và trạng thái xử lý." />
      <div className="table-panel">
        {orders.map((order) => (
          <div className="order-row" key={order.id}>
            <strong>#{order.id}</strong>
            <span>{order.status}</span>
            <span>{order.items.length} sản phẩm</span>
            <strong>{formatMoney(order.total)}</strong>
          </div>
        ))}
        {!orders.length && <div className="empty-state">Chưa có đơn hàng.</div>}
      </div>
    </>
  );
}
