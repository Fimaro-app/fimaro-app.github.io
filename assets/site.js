// Fimaro site runtime: language switch, pricing period, nav, reveal, downloads.
// Each page defines window.T = { uk: {...}, ru: {...}, en: {...} } (built by _build/build.py).
(function () {
  const SELF = document.currentScript && document.currentScript.src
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

  // ── Holiday decorations live in season.js, loaded only during a holiday.
  window.fmTr = tr
  if (root.dataset.season && SELF) {
    const sc = document.createElement('script')
    sc.src = SELF.replace(/site\.js(\?.*)?$/, 'season.js')
    sc.defer = true
    document.body.appendChild(sc)
  }

  loadRelease()
})()
