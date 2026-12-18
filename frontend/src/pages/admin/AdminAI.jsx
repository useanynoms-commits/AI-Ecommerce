import { useEffect, useMemo, useState } from 'react'
import { Brain, CheckCircle2, CircleAlert, LoaderCircle, ShieldCheck } from 'lucide-react'
import toast from 'react-hot-toast'
import { api } from '../../api/client'
import { errorMessage } from '../../lib/format'

const GEMINI_MODELS = [
  { id: 'gemini-3.8-flash', label: 'Gemini 3.8 Flash', detail: 'Recommended' },
  { id: 'gemini-3.7-flash', label: 'Gemini 3.7 Flash', detail: 'Fallback' },
  { id: 'gemini-3.6-flash', label: 'Gemini 3.6 Flash', detail: 'Fallback' },
  { id: 'gemini-3.5-flash', label: 'Gemini 3.5 Flash', detail: 'Fallback' },
]

const GEMINI_FALLBACKS = {
  'gemini-3.8-flash': ['gemini-3.7-flash', 'gemini-3.6-flash', 'gemini-3.5-flash'],
  'gemini-3.7-flash': ['gemini-3.6-flash', 'gemini-3.5-flash', 'gemini-3.8-flash'],
  'gemini-3.6-flash': ['gemini-3.5-flash', 'gemini-3.7-flash', 'gemini-3.8-flash'],
  'gemini-3.5-flash': ['gemini-3.6-flash', 'gemini-3.7-flash', 'gemini-3.8-flash'],
}

function modelName(id, liveModels = []) {
  return liveModels.find((item) => item.id === id)?.name || GEMINI_MODELS.find((item) => item.id === id)?.label || id
}

export default function AdminAI() {
  const [provider, setProvider] = useState('gemini')
  const [model, setModel] = useState('auto')
  const [fallbackModels, setFallbackModels] = useState(GEMINI_MODELS.map((item) => item.id))
  const [liveModels, setLiveModels] = useState([])
  const [apiKey, setApiKey] = useState('')
  const [status, setStatus] = useState(null)
  const [loading, setLoading] = useState(true)
  const [modelsLoading, setModelsLoading] = useState(false)
  const [saving, setSaving] = useState(false)
  const [removing, setRemoving] = useState(false)
  const [message, setMessage] = useState('')
  const [messageKind, setMessageKind] = useState('info')

  const modelOptions = useMemo(() => {
    const live = liveModels.map((item) => ({ id: item.id, label: item.name || item.id, detail: item.id }))
    return live.length ? live : GEMINI_MODELS
  }, [liveModels])

  const getFallbacks = (nextProvider, nextModel) => {
    if (nextProvider !== 'gemini') return []
    const availableIds = liveModels.map((item) => item.id)
    const sourceOrder = nextModel === 'auto'
      ? [...GEMINI_MODELS.map((item) => item.id), ...availableIds.filter((id) => id.toLowerCase().includes('flash-lite'))]
      : (GEMINI_FALLBACKS[nextModel] || [...availableIds, ...GEMINI_MODELS.map((item) => item.id)])
    return [...new Set(sourceOrder)].filter((id) => id !== nextModel && (!availableIds.length || availableIds.includes(id)))
  }

  const loadModels = async () => {
    setModelsLoading(true)
    try {
      const { data } = await api.get('/api/ai/settings/models')
      const models = data.models || []
      setLiveModels(models)
      setFallbackModels((current) => current.length ? current.filter((id) => !models.length || models.some((item) => item.id === id)) : [])
      return models
    } catch (e) {
      toast.error(`Could not load Gemini models: ${errorMessage(e)}`)
      return []
    } finally {
      setModelsLoading(false)
    }
  }

  const load = async () => {
    try {
      const { data } = await api.get('/api/ai/provider-config')
      setStatus(data)
      if (data.provider) setProvider(data.provider)
      if (data.model) setModel(data.model)
      if (data.fallback_models?.length) setFallbackModels(data.fallback_models)
      if (data.configured && data.provider === 'gemini') await loadModels()
    } catch (e) {
      setMessage(e?.response?.status === 401 || e?.response?.status === 403
        ? 'Sign in with an admin or seller account to manage AI.'
        : errorMessage(e))
      setMessageKind('error')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const changeProvider = (value) => {
    setProvider(value)
    setModel(value === 'gemini' ? 'auto' : 'openai/gpt-oss-20b')
    setFallbackModels(value === 'gemini' ? getFallbacks('gemini', 'auto') : [])
    setMessage('')
    setMessageKind('info')
  }

  const changeModel = (value) => {
    setModel(value)
    setFallbackModels(getFallbacks(provider, value))
  }

  const save = async (event) => {
    event.preventDefault()
    if (!apiKey.trim() && (!status?.configured || status.provider !== provider)) {
      setMessage(`Paste your ${provider === 'gemini' ? 'Gemini' : 'Groq'} API key to test the connection.`)
      setMessageKind('error')
      return
    }
    setSaving(true)
    setMessage('Testing the key and fallback models…')
    setMessageKind('info')
    try {
      const { data } = await api.post('/api/ai/provider-config', {
        provider,
        api_key: apiKey.trim(),
        model,
        fallback_models: fallbackModels,
      })
      setStatus(data)
      if (data.model) setModel(data.model)
      setFallbackModels(data.fallback_models || fallbackModels)
      setApiKey('')
      setMessageKind('success')
      const used = data.model_used_for_test && data.model_used_for_test !== model
        ? ` ${data.model_used_for_test} passed the test after the primary model was unavailable.`
        : ''
      setMessage(`${provider === 'gemini' ? 'Gemini' : 'Groq'} is connected. The key was verified and encrypted on the server.${used}`)
      toast.success(`${provider === 'gemini' ? 'Gemini' : 'Groq'} connected`)
      if (provider === 'gemini') await loadModels()
    } catch (e) {
      const error = errorMessage(e)
      setStatus((current) => current ? { ...current, connection_verified: false } : current)
      setMessage(error)
      setMessageKind('error')
      toast.error(error)
    } finally {
      setSaving(false)
    }
  }

  const clear = async () => {
    setRemoving(true)
    try {
      await api.delete('/api/ai/provider-config')
      setStatus({ configured: false, key_saved: false })
      setApiKey('')
      setMessage('The saved AI provider key was removed.')
      setMessageKind('success')
    } catch (e) {
      setMessage(errorMessage(e))
      setMessageKind('error')
    } finally {
      setRemoving(false)
    }
  }

  if (loading) return <div className="card flex items-center gap-2 p-6 text-slate-500"><LoaderCircle className="animate-spin" size={18} /> Loading AI settings…</div>

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <header className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <p className="mb-1 flex items-center gap-2 text-sm font-medium text-slate-500"><Brain size={17} /> Admin Studio</p>
          <h1 className="text-2xl font-semibold tracking-tight text-slate-900">AI provider</h1>
          <p className="mt-1 max-w-2xl text-sm text-slate-600">Choose a provider for the shopping assistant and AI product descriptions.</p>
        </div>
        <span className={`rounded-full border px-3 py-1.5 text-xs font-semibold ${status?.connection_verified ? 'border-slate-300 bg-white/70 text-slate-800' : 'border-slate-200 bg-white/50 text-slate-500'}`}>
          {status?.connection_verified ? 'Connected' : status?.configured ? 'Key saved · test connection' : 'Not connected'}
        </span>
      </header>

      <form onSubmit={save} className="card space-y-5 p-5 sm:p-6">
        <fieldset className="space-y-2">
          <legend className="mb-2 text-sm font-semibold text-slate-800">1. Choose a provider</legend>
          <div className="grid gap-3 sm:grid-cols-2">
            {[
              ['gemini', 'Google Gemini', 'Auto model fallback'],
              ['groq', 'Groq', 'Use an existing Groq key'],
            ].map(([id, title, subtitle]) => (
              <button key={id} type="button" onClick={() => changeProvider(id)} className={`rounded-2xl border p-4 text-left transition ${provider === id ? 'border-slate-500 bg-[var(--theme-section)] shadow-sm' : 'border-slate-200 bg-white/55 hover:border-slate-400'}`}>
                <span className="block font-semibold text-slate-900">{title}</span>
                <span className="mt-1 block text-sm text-slate-500">{subtitle}</span>
              </button>
            ))}
          </div>
        </fieldset>

        <label className="block space-y-1.5">
          <span className="text-sm font-semibold text-slate-800">2. Paste your {provider === 'gemini' ? 'Gemini' : 'Groq'} API key</span>
          <input className="input w-full" type="password" value={apiKey} onChange={(e) => setApiKey(e.target.value)} placeholder={status?.configured && status.provider === provider ? 'Configured server key will be reused when testing' : 'Paste API key here'} autoComplete="new-password" spellCheck="false" />
          <span className="block text-xs leading-5 text-slate-500">The key is tested by the backend, encrypted at rest, and never shown again.</span>
        </label>

        <label className="block space-y-1.5">
          <span className="text-sm font-semibold text-slate-800">3. Primary model</span>
          {provider === 'gemini' ? (
            <select className="input w-full" value={model} onChange={(e) => changeModel(e.target.value)}>
              <option value="auto">Auto · use the fallback order below</option>
              {modelOptions.map((item) => <option key={item.id} value={item.id}>{item.label} · {item.id}</option>)}
              {model !== 'auto' && !modelOptions.some((item) => item.id === model) && <option value={model}>{model} · saved model</option>}
            </select>
          ) : <input className="input w-full" value={model} onChange={(e) => setModel(e.target.value)} placeholder="Groq model ID" />}
        </label>

        {provider === 'gemini' && <section className="rounded-2xl border border-slate-200 bg-white/55 p-4">
          <div className="flex items-start justify-between gap-3">
            <div><h2 className="text-sm font-semibold text-slate-800">Automatic fallback order</h2><p className="mt-1 text-xs leading-5 text-slate-500">If Gemini can’t serve one model, the backend tries the next. Auto prioritizes listed Flash-Lite models when available.</p></div>
            {status?.configured && <button type="button" className="btn-secondary shrink-0" onClick={loadModels} disabled={modelsLoading}>{modelsLoading ? 'Loading…' : 'Refresh list'}</button>}
          </div>
          {fallbackModels.length ? <ol className="mt-3 grid gap-2 sm:grid-cols-2">
            {fallbackModels.map((id, index) => <li key={`${id}-${index}`} className="flex items-center gap-2 rounded-xl bg-[var(--theme-section)] px-3 py-2 text-sm text-slate-700"><span className="grid h-5 w-5 place-items-center rounded-full bg-white/80 text-xs font-semibold">{index + 1}</span>{modelName(id, liveModels)}</li>)}
          </ol> : <p className="mt-3 text-sm text-slate-500">Save a key to load models available to its Google project.</p>}
          <p className="mt-3 text-xs text-slate-500">Google’s model list does not show free-tier eligibility. Check this project’s quotas in Google AI Studio.</p>
        </section>}

        <div className="flex flex-wrap items-center gap-3">
          <button className="btn-primary min-w-48" type="submit" disabled={saving || loading}>{saving ? 'Testing connection…' : status?.key_saved ? 'Test & update connection' : `Test key & connect ${provider === 'gemini' ? 'Gemini' : 'Groq'}`}</button>
          {status?.key_saved && <button className="btn-secondary" type="button" onClick={clear} disabled={removing}>{removing ? 'Removing…' : 'Remove saved key'}</button>}
        </div>
        <div className="flex items-start gap-2 border-t border-slate-200/80 pt-4 text-xs text-slate-500"><ShieldCheck size={16} className="mt-0.5 shrink-0" /><span>Connection test runs before the new key is saved. If every model fails, the key is not stored.</span></div>
      </form>

      {message && <div className={`card flex items-start gap-3 p-4 ${messageKind === 'error' ? 'text-red-700' : 'text-slate-700'}`} role={messageKind === 'error' ? 'alert' : 'status'}>
        {messageKind === 'error' ? <CircleAlert size={19} className="mt-0.5 shrink-0" /> : messageKind === 'success' ? <CheckCircle2 size={19} className="mt-0.5 shrink-0" /> : <LoaderCircle size={19} className="mt-0.5 shrink-0 animate-spin" />}
        <p className="text-sm">{message}</p>
      </div>}
    </div>
  )
}
