import { useEffect, useState } from 'react'
import { Form, Link, NavLink, useNavigate } from 'react-router-dom'
import { ArrowRight, Menu, Search, ShoppingBag, UserRound, X } from 'lucide-react'
import { useAuthStore } from '../store/auth'
import { useCartStore } from '../store/cart'
import { useBrand } from '../context/BrandContext'

const navItems = [
  { to: '/', label: 'Discover', end: true },
  { to: '/search', label: 'Shop all' },
]

export default function Navbar() {
  const { user, logout, isAuthed, isSeller } = useAuthStore()
  const brand = useBrand()
  const cart = useCartStore((s) => s.items)
  const fetchCart = useCartStore((s) => s.fetch)
  const clearCart = useCartStore((s) => s.clear)
  const navigate = useNavigate()
  const [mobileOpen, setMobileOpen] = useState(false)
  const cartCount = cart.reduce((sum, item) => sum + item.quantity, 0)

  useEffect(() => {
    useAuthStore.persist?.rehydrate()
  }, [])

  useEffect(() => {
    // Guest carts also affect the quantity a shopper can still add.
    fetchCart().catch(() => {})
  }, [user?.id])

  const closeMenu = () => setMobileOpen(false)
  const navClass = ({ isActive }) => `site-nav__link${isActive ? ' is-active' : ''}`

  return (
    <header className="site-header">
      <div className="site-header__main">
        <button className="icon-button mobile-nav-toggle" type="button" onClick={() => setMobileOpen((open) => !open)} aria-label={mobileOpen ? 'Close menu' : 'Open menu'} aria-expanded={mobileOpen}>
          {mobileOpen ? <X size={20} /> : <Menu size={20} />}
        </button>
        <Link to="/" className="brand-lockup" aria-label="E-Commerce home" onClick={closeMenu}>
          {brand.logo_data_url ? <img className="brand-logo" src={brand.logo_data_url} alt="" /> : <span className="brand-wordmark">{brand.name}</span>}
        </Link>
        <Form className="store-search" action="/search" method="get" role="search">
          <Search size={17} aria-hidden="true" />
          <input name="q" type="search" placeholder="Search the collection" aria-label="Search products" />
          <kbd>↵</kbd>
        </Form>
        <div className="site-header__actions">
          <Link to={isAuthed() ? '/orders' : '/login'} className="icon-button account-action" aria-label={isAuthed() ? 'Your account and orders' : 'Sign in'}>
            <UserRound size={19} /><span className="action-label">{isAuthed() ? 'Account' : 'Sign in'}</span>
          </Link>
          {isAuthed() && <Link to="/wishlist" className="icon-button wishlist-action" aria-label="Wishlist"><span className="icon-heart" aria-hidden="true">♡</span><span className="action-label">Saved</span></Link>}
          <Link to="/cart" className="icon-button cart-action" aria-label={`Shopping bag${cartCount ? `, ${cartCount} items` : ''}`}>
            <span className="cart-icon-wrap"><ShoppingBag size={19} />{cartCount > 0 && <span className="cart-count">{cartCount}</span>}</span><span className="action-label">Bag</span>
          </Link>
        </div>
      </div>
      <nav className="site-nav" aria-label="Main navigation">
        {navItems.map((item) => <NavLink key={item.to} to={item.to} end={item.end} className={navClass}>{item.label}</NavLink>)}
        {isAuthed() && <NavLink to="/orders" className={navClass}>Orders</NavLink>}
        {isSeller() && <NavLink to="/admin" className={navClass}>Studio</NavLink>}
        <span className="site-nav__spacer" /><span className="delivery-note">Delivery and payment at checkout</span>
        {isAuthed() && <button className="site-nav__logout" onClick={() => { logout(); clearCart(); closeMenu(); navigate('/login') }}>Sign out <ArrowRight size={14} /></button>}
      </nav>
      {mobileOpen && <nav className="mobile-nav" aria-label="Mobile navigation">
        {navItems.map((item) => <NavLink key={item.to} onClick={closeMenu} to={item.to} end={item.end} className={navClass}>{item.label}</NavLink>)}
        {isAuthed() && <NavLink onClick={closeMenu} to="/orders" className={navClass}>Orders</NavLink>}
        {isAuthed() && <NavLink onClick={closeMenu} to="/wishlist" className={navClass}>Saved items</NavLink>}
        {isSeller() && <NavLink onClick={closeMenu} to="/admin" className={navClass}>Studio</NavLink>}
        {!isAuthed() && <Link onClick={closeMenu} to="/register" className="mobile-nav__join">Create an account <ArrowRight size={16} /></Link>}
      </nav>}
    </header>
  )
}
