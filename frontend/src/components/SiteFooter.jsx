import { useBrand } from '../context/BrandContext'

export default function SiteFooter() {
  const { name } = useBrand()
  return <footer className="site-footer">
    <div className="site-footer__inner">
      <a href="/" className="site-footer__brand">{name}</a>
      <p>Find a product, add it to your bag, then continue to checkout.</p>
      <span>© {new Date().getFullYear()} {name}</span>
    </div>
  </footer>
}
