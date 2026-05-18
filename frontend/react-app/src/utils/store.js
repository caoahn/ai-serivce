export function formatMoney(value) {
  return new Intl.NumberFormat('vi-VN', {
    style: 'currency',
    currency: 'VND',
    maximumFractionDigits: 0,
  }).format(value || 0);
}

export function asArray(data) {
  if (Array.isArray(data)) return data;
  if (Array.isArray(data?.results)) return data.results;
  if (Array.isArray(data?.items)) return data.items;
  return [];
}

export function productFallbackImage(product) {
  const label = encodeURIComponent(product?.category?.name || 'Product');
  const name = encodeURIComponent(product?.name || 'Outreach Commerce');
  return `data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='720' height='560' viewBox='0 0 720 560'%3E%3Crect width='720' height='560' fill='%23eef7f4'/%3E%3Ccircle cx='570' cy='120' r='120' fill='%23f4b860' opacity='.55'/%3E%3Crect x='90' y='120' width='540' height='320' rx='28' fill='%23ffffff'/%3E%3Ctext x='360' y='250' text-anchor='middle' font-family='Arial' font-size='34' font-weight='700' fill='%230f766e'%3E${label}%3C/text%3E%3Ctext x='360' y='308' text-anchor='middle' font-family='Arial' font-size='24' fill='%2317202a'%3E${name}%3C/text%3E%3C/svg%3E`;
}

export function isAdmin(user) {
  return user?.is_staff || user?.is_superuser || user?.profile?.role === 'ADMIN';
}
