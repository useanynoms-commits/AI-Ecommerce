import { useEffect, useState } from 'react'
import { ArrowRight, Check, Copy, Tag } from 'lucide-react'
import { Link } from 'react-router-dom'
import toast from 'react-hot-toast'
import { useBrand } from '../context/BrandContext'

const money = (amount) => new Intl.NumberFormat('en-IN', {
  style: 'currency', currency: 'INR', maximumFractionDigits: 0,
}).format(amount)

function expiryLabel(value) {
  if (!value) return null
  const expiry = new Date(value)
  if (Number.isNaN(expiry.getTime())) return null
  const days = Math.ceil((expiry.getTime() - Date.now()) / 86_400_000)
  const date = expiry.toLocaleDateString('en-IN', { day: 'numeric', month: 'short' })
  if (days <= 0) return `Ends today · ${date}`
  if (days <= 3) return `Ends in ${days} day${days === 1 ? '' : 's'} · ${date}`
  return `Valid till ${date}`
}

function offerText(coupon) {
  return coupon.discount_type === 'percent'
    ? `${coupon.discount_value}% off`
    : `${money(coupon.discount_value)} off`
}

export default function CouponStrip({ coupons = [] }) {
  const brand = useBrand()
  const [copied, setCopied] = useState('')
  const [active, setActive] = useState(0)
  const offers = coupons
  useEffect(() => {
    if (offers.length < 2) return undefined
    const timer = window.setInterval(() => setActive((index) => (index + 1) % offers.length), 4200)
    return () => window.clearInterval(timer)
  }, [offers.length])

  const copyCode = async (code) => {
    try {
      await navigator.clipboard.writeText(code)
      setCopied(code)
      toast.success(`${code} copied — apply it at checkout.`)
      window.setTimeout(() => setCopied((value) => value === code ? '' : value), 2400)
    } catch {
      toast.error(`Use code ${code} at checkout.`)
    }
  }

  return <section className={`coupon-strip${offers.length ? '' : ' coupon-strip--empty'}`} aria-labelledby="coupon-strip-title">
    {offers.length === 0 && <div className="coupon-strip__intro"><span className="coupon-strip__icon" aria-hidden="true"><Tag size={16} /></span><strong id="coupon-strip-title">Offers from {brand.name} coming soon</strong></div>}
    {offers.length ? <div className="coupon-strip__offers" aria-label="Available coupons">
      {[offers[active % offers.length]].map((coupon) => {
        const expiry = expiryLabel(coupon.expires_at)
        return <article className="coupon-offer is-active" key={coupon.id}>
          <div className="coupon-offer__value">
            <strong>{offerText(coupon)}</strong>
            {coupon.display_line && <span>{coupon.display_line}</span>}
            {coupon.min_order_amount > 0 && <span>on orders of at least {money(coupon.min_order_amount)}</span>}
            {expiry && <span className={expiry.startsWith('Ends') ? 'coupon-offer__expiry coupon-offer__expiry--soon' : 'coupon-offer__expiry'}>{expiry}</span>}
          </div>
          <button className="coupon-offer__code" type="button" onClick={() => copyCode(coupon.code)} aria-label={`${copied === coupon.code ? 'Copied' : 'Copy'} coupon code ${coupon.code}`}>
            <span>{coupon.code}</span>{copied === coupon.code ? <Check size={15} /> : <Copy size={14} />}
          </button>
        </article>
      })}
    </div> : <Link className="coupon-strip__shop-link" to="/search">Shop the collection <ArrowRight size={16} /></Link>}
    {offers.length > 0 && <Link className="coupon-strip__shop-link" to="/search">Shop now <ArrowRight size={16} /></Link>}
  </section>
}
