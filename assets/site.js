// Fimaro site runtime: language switch, pricing period, nav, reveal, downloads.
// Each page defines window.T = { uk: {...}, ru: {...}, en: {...} } (built by _build/build.py).
(function () {
  const T = window.T || {}
  const LANGS = ['uk', 'ru', 'en']
  const KEY = 'wh-lang' // kept from the old site so a saved choice survives

  function pickLang() {
    const q = new URLSearchParams(location.search).get('lang')
    if (LANGS.includes(q)) return q
    const saved = localStorage.getItem(KEY)
    if (LANGS.includes(saved)) return saved
    // Ukrainian by default; English for browsers that are neither uk nor ru.
    const nav = (navigator.language || 'uk').slice(0, 2)
    return nav === 'uk' || nav === 'ru' ? 'uk' : 'en'
  }

  // ── Theme: light / dark. The <head> script already set data-theme before paint.
  const THEME_KEY = 'fm-theme'
  const root = document.documentElement
  const themeMeta = document.querySelector('meta[name="theme-color"]')
  function setTheme(t, save) {
    root.dataset.theme = t
    if (themeMeta) themeMeta.content = t === 'dark' ? '#0B0B10' : '#FBFAF7'
    if (save) try { localStorage.setItem(THEME_KEY, t) } catch (e) {}
  }
  setTheme(root.dataset.theme === 'dark' ? 'dark' : 'light', false)
  document.querySelectorAll('[data-theme-toggle]').forEach(b => b.addEventListener('click', () => {
    setTheme(root.dataset.theme === 'dark' ? 'light' : 'dark', true)
  }))
  const mq = window.matchMedia && matchMedia('(prefers-color-scheme: dark)')
  if (mq && mq.addEventListener) mq.addEventListener('change', e => {
    let saved = null
    try { saved = localStorage.getItem(THEME_KEY) } catch (err) {}
    if (!saved) setTheme(e.matches ? 'dark' : 'light', false)
  })

  // ── Legal pages: the sidebar shows one section at a time (deep links via #id).
  const legal = document.querySelector('.legal')
  if (legal) {
    legal.classList.add('js-legal')
    const links = [...legal.querySelectorAll('[data-sec]')]
    const secs = [...legal.querySelectorAll('.lsec')]
    const show = (id, scroll) => {
      if (!secs.some(s => s.id === id)) id = secs[0] && secs[0].id
      secs.forEach(s => s.classList.toggle('on', s.id === id))
      links.forEach(l => l.classList.toggle('on', l.dataset.sec === id))
      if (scroll && window.innerWidth <= 960) legal.querySelector('.legal-body').scrollIntoView({ behavior: 'smooth', block: 'start' })
    }
    links.forEach(l => l.addEventListener('click', e => {
      e.preventDefault()
      history.replaceState(null, '', '#' + l.dataset.sec)
      show(l.dataset.sec, true)
    }))
    show(location.hash.slice(1), false)
    window.addEventListener('hashchange', () => show(location.hash.slice(1), false))
  }

  let lang = pickLang()
  let period = 'm'

  function tr(key) {
    return (T[lang] && T[lang][key]) ?? (T.uk && T.uk[key]) ?? null
  }

  function applyLang(next) {
    lang = next
    localStorage.setItem(KEY, lang)
    document.documentElement.lang = lang === 'uk' ? 'uk' : lang
    document.querySelectorAll('[data-i18n]').forEach(el => {
      const v = tr(el.dataset.i18n)
      if (v != null) el.innerHTML = v
    })
    document.querySelectorAll('[data-i18n-attr]').forEach(el => {
      el.dataset.i18nAttr.split(';').forEach(pair => {
        const [attr, key] = pair.split(':')
        const v = tr(key)
        if (v != null) el.setAttribute(attr, v.replace(/<[^>]+>/g, ''))
      })
    })
    const title = tr('page.title'); if (title) document.title = title.replace(/<[^>]+>/g, '')
    const desc = tr('page.desc'); if (desc) document.querySelector('meta[name="description"]')?.setAttribute('content', desc)
    document.querySelectorAll('.lang button').forEach(b => b.classList.toggle('on', b.dataset.lang === lang))
    applyPeriod(period)
    updateDlMeta()
  }

  // ── Pricing: month / year (-20%, the same discount the app gives) ──
  function fmt(n) { return '₴' + Number(n).toLocaleString('uk-UA').replace(/\u00a0/g, ' ') }
  function applyPeriod(p) {
    period = p
    document.querySelectorAll('.bill button').forEach(b => b.classList.toggle('on', b.dataset.period === p))
    document.querySelectorAll('[data-price]').forEach(el => {
      const [m, y] = el.dataset.price.split('/').map(Number)
      el.textContent = fmt(p === 'y' ? y : m)
    })
    document.querySelectorAll('[data-note]').forEach(el => {
      const [m, yTotal, saved] = el.dataset.note.split('/').map(Number)
      if (!m) { el.textContent = tr('pricing.free_note') || ''; return }
      el.textContent = p === 'y'
        ? (tr('pricing.year_note') || '').replace('{total}', fmt(yTotal)).replace('{saved}', fmt(saved))
        : (tr('pricing.day_note') || '').replace('{day}', fmt(Math.round(m / 30)))
    })
  }

  // ── Direct .exe link and version from the latest GitHub release ──
  let release = null
  function updateDlMeta() {
    if (!release) return
    document.querySelectorAll('.dl-meta').forEach(el => {
      el.textContent = (tr('dl.meta') || 'v{v} · {mb} MB · Windows')
        .replace('{v}', release.v).replace('{mb}', release.mb)
    })
  }
  async function loadRelease() {
    try {
      const res = await fetch('https://api.github.com/repos/Fimaro-App/fimaro-releases/releases/latest')
      if (!res.ok) return
      const data = await res.json()
      const exe = (data.assets || []).find(a => /\.exe$/i.test(a.name))
      if (!exe) return
      release = { v: (data.tag_name || '').replace(/^v/, ''), mb: Math.round(exe.size / 1048576) }
      document.querySelectorAll('[data-dl]').forEach(a => { a.href = exe.browser_download_url })
      updateDlMeta()
    } catch { /* keep the releases page link */ }
  }

  // ── Wiring ──
  document.querySelectorAll('.lang button').forEach(b => b.addEventListener('click', () => applyLang(b.dataset.lang)))
  document.querySelectorAll('.bill button').forEach(b => b.addEventListener('click', () => applyPeriod(b.dataset.period)))

  const nav = document.querySelector('.nav')
  const onScroll = () => nav && nav.classList.toggle('scrolled', scrollY > 8)
  addEventListener('scroll', onScroll, { passive: true }); onScroll()

  const burger = document.querySelector('.burger'), mnav = document.querySelector('.mnav')
  burger?.addEventListener('click', () => {
    const open = mnav.classList.toggle('open')
    burger.setAttribute('aria-expanded', String(open))
  })
  mnav?.querySelectorAll('a').forEach(a => a.addEventListener('click', () => mnav.classList.remove('open')))

  // Reveal on scroll, staggered inside a group
  const els = [...document.querySelectorAll('.rv')]
  if ('IntersectionObserver' in window) {
    const groups = new Map()
    els.forEach(el => {
      const p = el.parentElement, i = groups.get(p) || 0
      el.style.transitionDelay = Math.min(i * 70, 350) + 'ms'
      groups.set(p, i + 1)
    })
    const io = new IntersectionObserver(entries => entries.forEach(e => {
      if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target) }
    }), { threshold: .12, rootMargin: '0px 0px -40px 0px' })
    els.forEach(el => io.observe(el))
  } else els.forEach(el => el.classList.add('in'))

  applyLang(lang)
  loadRelease()
})()
