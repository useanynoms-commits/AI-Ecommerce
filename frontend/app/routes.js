import { index, layout, route } from '@react-router/dev/routes'

export default [
  route('sitemap.xml', 'routes/sitemap.jsx'),
  route('robots.txt', 'routes/robots.jsx'),
  layout('routes/site.jsx', [
    index('routes/home.jsx'),
    route('search', 'routes/search.jsx'),
    route('product/:id', 'routes/product.jsx'),
    route('login', 'routes/login.jsx'),
    route('register', 'routes/register.jsx'),
    route('cart', 'routes/cart.jsx'),
    route('checkout', 'routes/checkout.jsx'),
    route('checkout/success', 'routes/checkout-success.jsx'),
    route('checkout/cancel', 'routes/checkout-cancel.jsx'),
    route('orders', 'routes/orders.jsx'),
    route('wishlist', 'routes/wishlist.jsx'),
    route('admin', 'routes/admin-layout.jsx', [
      index('routes/admin-index.jsx'),
      route('dashboard', 'routes/admin-dashboard.jsx'),
      route('products', 'routes/admin-products.jsx'),
      route('categories', 'routes/admin-categories.jsx'),
      route('orders', 'routes/admin-orders.jsx'),
      route('coupons', 'routes/admin-coupons.jsx'),
      route('customization', 'routes/admin-customization.jsx'),
      route('brand', 'routes/admin-brand.jsx'),
      route('ai', 'routes/admin-ai.jsx'),
    ]),
    route('*', 'routes/not-found.jsx'),
  ]),
]
