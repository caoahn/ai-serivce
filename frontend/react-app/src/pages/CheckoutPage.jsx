import { Check } from 'lucide-react';
import React, { useEffect, useState } from 'react';

import { api } from '../api';
import { useAuth } from '../auth/AuthContext';
import AuthRequired from '../components/AuthRequired';
import PageHeader from '../components/PageHeader';
import { formatMoney } from '../utils/store';

export default function CheckoutPage() {
  const { user } = useAuth();
  const [province, setProvince] = useState('HCM');
  const [district, setDistrict] = useState('Quận 1');
  const [street, setStreet] = useState('123 Nguyễn Huệ');
  const [fee, setFee] = useState(25000);
  const [result, setResult] = useState(null);

  useEffect(() => {
    api.shippingFee(province).then((data) => setFee(data.shipping_fee)).catch(console.error);
  }, [province]);

  async function submit() {
    const order = await api.createOrder({
      user_id: user.id,
      payment_method: 'COD',
      shipping_fee: fee,
      shipping_address: { province, district, street },
    });
    setResult(order);
  }

  if (!user) return <AuthRequired />;

  return (
    <>
      <PageHeader title="Thanh toán" subtitle="Tạo đơn hàng COD từ giỏ hàng hiện tại." />
      <section className="form-panel">
        <label>
          <span>Tỉnh/Thành</span>
          <input value={province} onChange={(event) => setProvince(event.target.value)} />
        </label>
        <label>
          <span>Quận/Huyện</span>
          <input value={district} onChange={(event) => setDistrict(event.target.value)} />
        </label>
        <label>
          <span>Địa chỉ</span>
          <input value={street} onChange={(event) => setStreet(event.target.value)} />
        </label>
        <div className="notice">Phí vận chuyển: {formatMoney(fee)}</div>
        <button className="button primary" onClick={submit}>
          <Check size={18} /> Đặt hàng COD
        </button>
      </section>
      {result && (
        <div className="notice success">
          Đã tạo đơn #{result.id} với tổng tiền {formatMoney(result.total)}.
        </div>
      )}
    </>
  );
}
