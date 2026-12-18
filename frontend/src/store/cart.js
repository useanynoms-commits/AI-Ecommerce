import { create } from 'zustand'
import { api } from '../api/client'

let revision = 0
let fetchSequence = 0
let temporaryId = -1
const pending = new Set()

export const useCartStore = create((set, get) => ({
  items: [],
  loading: false,
  loaded: false,
  loadError: false,
  mutating: false,
  fetch: async () => {
    const sequence = ++fetchSequence
    const startedAt = revision
    set({ loading: true, loadError: false })
    try {
      const { data } = await api.get('/api/cart')
      if (sequence === fetchSequence && startedAt === revision && pending.size === 0) {
        set({ items: data, loaded: true })
      }
    } catch (error) {
      if (sequence === fetchSequence) set({ loadError: true })
      throw error
    } finally {
      if (sequence === fetchSequence) set({ loading: false })
    }
  },
  add: async (product_id, quantity = 1, product = null) => {
    const key = `product:${product_id}`
    if (pending.has(key)) throw new Error('This product is already being added.')
    const previous = get().items.filter((item) => item.product_id === product_id)
    const current = previous.reduce((sum, item) => sum + item.quantity, 0)
    const temp = temporaryId--
    const optimistic = {
      id: previous[0]?.id ?? temp,
      user_id: previous[0]?.user_id ?? 0,
      product_id,
      quantity: current + quantity,
      product_name: product?.name ?? previous[0]?.product_name,
      product_price: product?.price ?? previous[0]?.product_price,
      product_stock: product?.stock ?? previous[0]?.product_stock,
      product_image_url: product?.image_url ?? previous[0]?.product_image_url,
      pending: true,
    }
    pending.add(key)
    revision++
    set((state) => ({ mutating: true, items: [...state.items.filter((item) => item.product_id !== product_id), optimistic] }))
    try {
      const { data } = await api.post('/api/cart', { product_id, quantity })
      set((state) => ({ items: [
        ...state.items.filter((item) => item.product_id !== product_id),
        { ...optimistic, ...data, pending: false },
      ] }))
    } catch (error) {
      set((state) => ({ items: [...state.items.filter((item) => item.product_id !== product_id), ...previous] }))
      throw error
    } finally {
      pending.delete(key)
      revision++
      set({ mutating: pending.size > 0 })
      if (pending.size === 0) get().fetch().catch(() => {})
    }
  },
  update: async (cart_id, quantity) => {
    const key = `cart:${cart_id}`
    if (pending.has(key)) throw new Error('This cart item is already being updated.')
    const previous = get().items.find((item) => item.id === cart_id)
    pending.add(key); revision++
    set((state) => ({ mutating: true, items: state.items.map((item) => item.id === cart_id ? { ...item, quantity, pending: true } : item) }))
    try {
      const { data } = await api.put(`/api/cart/${cart_id}`, { quantity })
      set((state) => ({ items: state.items.map((item) => item.id === cart_id ? { ...item, ...data, pending: false } : item) }))
    } catch (error) {
      if (previous) set((state) => ({ items: state.items.map((item) => item.id === cart_id ? previous : item) }))
      throw error
    } finally {
      pending.delete(key); revision++
      set({ mutating: pending.size > 0 })
      if (!pending.size) get().fetch().catch(() => {})
    }
  },
  remove: async (cart_id) => {
    const key = `cart:${cart_id}`
    if (pending.has(key)) throw new Error('This cart item is already being updated.')
    const previous = get().items.find((item) => item.id === cart_id)
    pending.add(key); revision++
    set((state) => ({ mutating: true, items: state.items.filter((item) => item.id !== cart_id) }))
    try {
      await api.delete(`/api/cart/${cart_id}`)
    } catch (error) {
      if (previous) set((state) => ({ items: [...state.items.filter((item) => item.id !== cart_id), previous] }))
      throw error
    } finally {
      pending.delete(key); revision++
      set({ mutating: pending.size > 0 })
      if (!pending.size) get().fetch().catch(() => {})
    }
  },
  clear: () => { revision++; set({ items: [], loaded: false, loadError: false }) },
}))
