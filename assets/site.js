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
  // No saved choice: follow the clock (light 07:00–18:59, dark otherwise),
  // re-checked every few minutes so an open tab darkens in the evening.
  const byClock = () => { const h = new Date().getHours(); return h >= 7 && h < 19 ? 'light' : 'dark' }
  setInterval(() => {
    let saved = null
    try { saved = localStorage.getItem(THEME_KEY) } catch (err) {}
    if (saved !== 'light' && saved !== 'dark' && root.dataset.theme !== byClock()) setTheme(byClock(), false)
  }, 5 * 60 * 1000)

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
      // other platforms on /download/: match by file-name ending, skip names containing data-not
      document.querySelectorAll('[data-asset]').forEach(a => {
        const hit = (data.assets || []).find(x => x.name.endsWith(a.dataset.asset) && !(a.dataset.not && x.name.includes(a.dataset.not)))
        if (hit) a.href = hit.browser_download_url
      })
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
  // ── Download clicks → privacy-friendly analytics event (only if GoatCounter is enabled)
  document.addEventListener('click', e => {
    const a = e.target.closest && e.target.closest('[data-dl]')
    if (a && window.goatcounter && window.goatcounter.count) window.goatcounter.count({ path: 'download-click', title: location.pathname, event: true })
  })

  // ── Savings calculator (home)
  const calc = document.querySelector('[data-calc]')
  if (calc) {
    const prices = JSON.parse(calc.dataset.prices), names = JSON.parse(calc.dataset.names)
    const fmt = n => '₴' + Math.round(n).toLocaleString('uk-UA').replace(/,/g, ' ')
    const run = () => {
      let now = 0
      calc.querySelectorAll('.calc-row').forEach(r => {
        const cb = r.querySelector('[data-tool]'), inp = r.querySelector('input[type=number]')
        if (cb && cb.checked && inp) now += Math.max(0, parseFloat(inp.value) || 0)
      })
      const sel = calc.querySelector('[data-team]')
      const team = sel.value
      const seats = Number(sel.selectedOptions[0]?.dataset.seats) || 1
      now *= seats // tools charge per person; Fimaro is one price for the team
      const fim = prices[team]
      const save = (now - fim) * 12
      calc.querySelector('[data-now]').textContent = fmt(now)
      calc.querySelector('[data-fim]').textContent = fmt(fim)
      calc.querySelector('[data-plan]').textContent = names[team]
      const out = calc.querySelector('[data-save]')
      out.textContent = save > 0 ? fmt(save) : (tr('sv.nosave') || '—')
      out.classList.toggle('nosave', save <= 0)
    }
    calc.addEventListener('input', run)
    calc.addEventListener('change', run)
    run()
  }

  // ── Plan quiz (home)
  const quiz = document.querySelector('[data-quiz]')
  if (quiz) {
    const prices = JSON.parse(quiz.dataset.prices)
    const ans = {}
    const res = quiz.querySelector('.qz-res')
    const show = () => {
      if (!(1 in ans && 2 in ans && 3 in ans)) { res.hidden = true; return }
      const team = ans[1], biz = ans[2], need = ans[3]
      const plan = team > 15 || biz > 10 ? 'enterprise' : team > 5 || biz > 2 ? 'holding' : team > 1 || biz === 2 ? 'business' : need ? 'pro' : 'free'
      res.querySelector('[data-plan]').textContent = plan.toUpperCase()
      res.querySelector('[data-price]').textContent = '₴' + prices[plan].toLocaleString('uk-UA') + (tr('pricing.per') || '')
      res.querySelector('[data-why]').innerHTML = tr('qz.why.' + plan) || ''
      res.hidden = false
    }
    quiz.querySelectorAll('.qz-q').forEach(q => q.querySelectorAll('button').forEach(b => b.addEventListener('click', () => {
      q.querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b))
      ans[q.dataset.q] = +b.dataset.v
      show()
    })))
    quiz.querySelector('[data-reset]').addEventListener('click', () => {
      for (const k in ans) delete ans[k]
      quiz.querySelectorAll('.qz-opts button').forEach(x => x.classList.remove('on'))
      show()
    })
    document.querySelectorAll('.lang button').forEach(b => b.addEventListener('click', () => setTimeout(show)))
  }

  // ── Changelog: list of releases from GitHub
  const cl = document.querySelector('[data-changelog]')
  if (cl) {
    const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]))
    const md = body => {
      const items = []
      const out = []
      ;(body || '').split(/\r?\n/).forEach(line => {
        const m = line.match(/^\s*[-*]\s+(.*)/)
        if (m) items.push('<li>' + esc(m[1]) + '</li>')
        else if (line.trim() && !/^#+\s/.test(line)) out.push('<p>' + esc(line.trim()) + '</p>')
      })
      return (items.length ? '<ul>' + items.join('') + '</ul>' : '') + out.join('')
    }
    fetch('https://api.github.com/repos/Fimaro-App/fimaro-releases/releases?per_page=15')
      .then(r => r.ok ? r.json() : Promise.reject(r.status))
      .then(list => {
        const loc = lang === 'en' ? 'en-GB' : lang === 'ru' ? 'ru-UA' : 'uk-UA'
        cl.innerHTML = list.filter(r => !r.draft).map((r, i) => {
          const d = new Date(r.published_at).toLocaleDateString(loc, { day: 'numeric', month: 'long', year: 'numeric' })
          const body = md(r.body) || '<p>' + esc(tr('cl.empty') || '') + '</p>'
          return `<article class="rel"><div class="rel-h"><b>${esc(r.tag_name || r.name)}</b><span>${d}</span>${i === 0 ? '<span class="new">latest</span>' : ''}</div>${body}</article>`
        }).join('')
      })
      .catch(() => { cl.innerHTML = '<p class="muted">' + esc(tr('cl.err') || '') + '</p>' })
  }

  // ── Niche explorer: a tab per niche; its modules light up in the grid below.
  document.querySelectorAll('[data-explorer]').forEach(box => {
    let sets = {}
    try { sets = JSON.parse(box.dataset.mods) } catch (e) { return }
    const tabs = box.querySelectorAll('[data-niche]')
    const mods = box.querySelectorAll('[data-mod]')
    const count = box.querySelector('[data-xm-count]')
    const link = box.querySelector('[data-xm-link]')
    tabs.forEach(tab => tab.addEventListener('click', () => {
      const id = tab.dataset.niche
      const on = new Set(sets[id] || [])
      tabs.forEach(t => { const sel = t === tab; t.classList.toggle('on', sel); t.setAttribute('aria-selected', sel ? 'true' : 'false') })
      mods.forEach(m => {
        const was = m.classList.contains('on')
        const now = on.has(m.dataset.mod)
        m.classList.toggle('on', now)
        if (now && !was) { m.classList.add('pop'); setTimeout(() => m.classList.remove('pop'), 300) }
      })
      if (count) count.textContent = on.size
      if (link) link.href = id + '/'
    }))
  })

  // ── Holiday decorations: the <head> script set data-season (newyear,
  // halloween, easter). A few drifting symbols plus a greeting the visitor
  // can close; closing hides them until the same holiday next year.
  const season = root.dataset.season
  // Plain SVG shapes, not colour emoji: animated emoji layers stop some
  // browsers from painting the page underneath.
  const svg = (body, vb = '0 0 24 24') => '<svg viewBox="' + vb + '" width="1em" height="1em">' + body + '</svg>'
  const BAT = svg('<path fill="#1F1530" stroke="#A78BFA" stroke-width=".6" d="M12 9c.8-1.4 1.6-1.6 2-1 .3-.6.9-.9 1.4-.5 1.5-1.6 4.3-2 7.6-.5-2 .6-3 2-3 3.6-1.3-.7-2.6-.5-3.4.5-.9-.6-2-.3-2.6.6-.7-.3-1.4-.2-2 .5-.6-.7-1.3-.8-2-.5-.6-.9-1.7-1.2-2.6-.6-.8-1-2.1-1.2-3.4-.5 0-1.6-1-3-3-3.6 3.3-1.5 6.1-1.1 7.6.5.5-.4 1.1-.1 1.4.5.4-.6 1.2-.4 2 1z"/>')
  const PUMPKIN = svg('<path fill="#F97316" d="M12 7c5 0 8 2.6 8 6.5S17 20 12 20s-8-2.6-8-6.5S7 7 12 7z"/><path fill="none" stroke="#C2410C" stroke-width="1" d="M12 7c-2 2-2 11 0 13M12 7c2 2 2 11 0 13M7.5 8.5c-1.5 3-1.5 8 0 10.5M16.5 8.5c1.5 3 1.5 8 0 10.5"/><path fill="#65A30D" d="M11.4 3.5h1.4l-.2 4h-1z"/>')
  const PETAL = svg('<g fill="#F9A8D4">' + [0, 72, 144, 216, 288].map(a => '<ellipse cx="12" cy="7" rx="3" ry="5" transform="rotate(' + a + ' 12 12)"/>').join('') + '</g><circle cx="12" cy="12" r="2.4" fill="#FACC15"/>')
  const EGG = svg('<path fill="#FDE68A" d="M12 3c3.6 0 6.5 6 6.5 10.5S15.6 21 12 21s-6.5-3-6.5-7.5S8.4 3 12 3z"/><path fill="none" stroke="#EC4899" stroke-width="1.3" d="M6 12l2-1.5 2 1.5 2-1.5 2 1.5 2-1.5 2 1.5"/><circle cx="9.5" cy="16" r="1" fill="#22C55E"/><circle cx="14.5" cy="16" r="1" fill="#3B82F6"/>')
  const FX = { newyear: { sym: ['❄', '❅', '❆'], n: 34, kind: 'fall', icon: '🎄' },
               halloween: { sym: [BAT, PUMPKIN, BAT], n: 14, kind: 'fall', slow: true, icon: '🎃', html: true },
               easter: { sym: [PETAL, PETAL, EGG], n: 18, kind: 'fall', icon: '🐣', html: true } }[season]
  if (FX) {
    const layer = document.createElement('div')
    layer.className = 'season-fx ' + FX.kind
    layer.setAttribute('aria-hidden', 'true')
    if (!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches)) {
      for (let i = 0; i < FX.n; i++) {
        const el = document.createElement('i')
        if (FX.html) el.innerHTML = FX.sym[i % FX.sym.length]
        else el.textContent = FX.sym[i % FX.sym.length]
        el.style.left = (Math.random() * 100).toFixed(2) + '%'
        el.style.fontSize = ((FX.html ? 16 : 10) + Math.random() * 12).toFixed(0) + 'px'
        el.style.animationDuration = (FX.slow ? 16 + Math.random() * 12 : 9 + Math.random() * 9).toFixed(1) + 's'
        el.style.animationDelay = (-Math.random() * 20).toFixed(1) + 's'
        el.style.opacity = (0.35 + Math.random() * 0.5).toFixed(2)
        layer.appendChild(el)
      }
    }
    document.body.appendChild(layer)
    const chip = document.createElement('div')
    chip.className = 'season-chip'
    chip.innerHTML = '<span class="season-ic"></span><span data-i18n="season.' + season + '"></span><button type="button">×</button>'
    chip.querySelector('.season-ic').textContent = FX.icon
    chip.querySelector('[data-i18n]').textContent = tr('season.' + season) || ''
    const btn = chip.querySelector('button')
    btn.title = btn.ariaLabel = tr('season.off') || ''
    btn.addEventListener('click', () => {
      const now = new Date()
      try { localStorage.setItem('fm-season-off', season + (now.getFullYear() - (now.getMonth() === 0 ? 1 : 0))) } catch (e) {}
      delete root.dataset.season
      layer.remove(); chip.remove()
    })
    document.body.appendChild(chip)
  }

  loadRelease()
})()
