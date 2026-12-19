// Holiday decorations. site.js loads this file only when the <head> script
// set <html data-season> (newyear, halloween, easter): see _build/build.py.
(function () {
  const root = document.documentElement
  const season = root.dataset.season
  if (!season) return
  const tr = window.fmTr || (() => null)
  const reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches
  const dark = () => root.dataset.theme === 'dark'
  const rnd = (a, b) => a + Math.random() * (b - a)
  const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html) e.innerHTML = html; return e }
  const cleanup = []

  // ── Full-screen canvas for particles (smooth, one layer, pauses when hidden)
  function particles(make, draw, density) {
    if (reduce) return
    const c = el('canvas', 'season-canvas')
    c.setAttribute('aria-hidden', 'true')
    document.body.appendChild(c)
    const ctx = c.getContext('2d')
    let w = 0, h = 0, items = [], raf = 0
    const resize = () => {
      const dpr = Math.min(window.devicePixelRatio || 1, 2)
      w = innerWidth; h = innerHeight
      c.width = w * dpr; c.height = h * dpr
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
      const n = Math.round(Math.min(density.max, w / density.per))
      while (items.length < n) items.push(make(w, h, true))
      items.length = n
    }
    resize()
    addEventListener('resize', resize)
    const tick = t => {
      ctx.clearRect(0, 0, w, h)
      for (let i = 0; i < items.length; i++) if (draw(ctx, items[i], t, w, h) === false) items[i] = make(w, h, false)
      raf = requestAnimationFrame(tick)
    }
    raf = requestAnimationFrame(tick)
    document.addEventListener('visibilitychange', () => {
      cancelAnimationFrame(raf)
      if (!document.hidden) raf = requestAnimationFrame(tick)
    })
    cleanup.push(() => { cancelAnimationFrame(raf); c.remove() })
  }

  // ── Hat on the logo mark
  function hat(svg) {
    document.querySelectorAll('.nav .brand').forEach(b => {
      const s = el('span', 'season-hat', svg)
      s.setAttribute('aria-hidden', 'true')
      b.appendChild(s)
      cleanup.push(() => s.remove())
    })
  }

  // ── Greeting in the corner; × hides everything until next year's holiday
  function chip(icon, key, extra) {
    const c = el('div', 'season-chip')
    c.innerHTML = '<span class="season-ic"></span><span class="season-txt"><b data-i18n="' + key + '"></b><small></small></span><button type="button">×</button>'
    c.querySelector('.season-ic').textContent = icon
    c.querySelector('b').textContent = tr(key) || ''
    const btn = c.querySelector('button')
    btn.title = btn.ariaLabel = tr('season.off') || ''
    btn.addEventListener('click', () => {
      const now = new Date()
      try { localStorage.setItem('fm-season-off', season + (now.getFullYear() - (now.getMonth() === 0 ? 1 : 0))) } catch (e) {}
      delete root.dataset.season
      cleanup.forEach(f => f())
    })
    document.body.appendChild(c)
    cleanup.push(() => c.remove())
    if (extra) extra(c.querySelector('small'))
  }

  // ═══ New Year ═══════════════════════════════════════════════════════════
  if (season === 'newyear') {
    root.classList.add('ss-ny')
    // Snow: three depths, a slow wind that changes direction.
    particles(
      (w, h, first) => {
        const z = Math.random()
        return { x: rnd(0, w), y: first ? rnd(-h, h) : rnd(-40, -5), r: 0.7 + z * 2.8, vy: 0.35 + z * 1.15, ph: rnd(0, 6.28), a: 0.35 + z * 0.6 }
      },
      (ctx, f, t, w, h) => {
        const wind = Math.sin(t / 6000) * 0.6
        f.y += f.vy
        f.x += wind * f.vy + Math.sin(t / 1400 + f.ph) * 0.35
        if (f.x > w + 10) f.x = -10
        if (f.x < -10) f.x = w + 10
        if (f.y > h + 10) return false
        ctx.beginPath()
        ctx.arc(f.x, f.y, f.r, 0, 6.283)
        ctx.fillStyle = dark() ? 'rgba(255,255,255,' + f.a + ')' : 'rgba(120,160,225,' + f.a + ')'
        ctx.fill()
      },
      { per: 9, max: 170 },
    )

    // Garland of lights hanging under the header.
    const COLORS = ['#FF4D5E', '#FFC93C', '#33D0E0', '#5EE07A', '#B197FC']
    document.querySelectorAll('.nav').forEach(nav => {
      const g = el('div', 'garland')
      g.setAttribute('aria-hidden', 'true')
      nav.appendChild(g)
      const build = () => {
        const W = nav.clientWidth, seg = W < 700 ? 120 : 170, sag = 14
        let wire = '', bulbs = '', k = 0
        for (let x0 = 0; x0 < W; x0 += seg) {
          wire += (x0 === 0 ? 'M0 2' : '') + ' Q' + (x0 + seg / 2) + ' ' + (2 + sag * 2) + ' ' + (x0 + seg) + ' 2'
          for (const t of [0.18, 0.5, 0.82]) {
            const x = x0 + t * seg, y = 2 + 4 * sag * t * (1 - t)
            const c = COLORS[k % COLORS.length]
            bulbs += '<g class="bulb" style="--c:' + c + ';animation-delay:' + (-(k * 0.37) % 2.4).toFixed(2) + 's" transform="translate(' + x.toFixed(1) + ' ' + y.toFixed(1) + ')">'
              + '<rect x="-2.2" y="-1" width="4.4" height="4" rx="1" fill="#4B5563"/><ellipse cx="0" cy="8" rx="4.2" ry="6" fill="' + c + '"/></g>'
            k++
          }
        }
        g.innerHTML = '<svg width="' + W + '" height="44" viewBox="0 0 ' + W + ' 44"><path d="' + wire + '" fill="none" stroke="#3F4654" stroke-width="1.4"/>' + bulbs + '</svg>'
      }
      build()
      let to
      addEventListener('resize', () => { clearTimeout(to); to = setTimeout(build, 150) })
      cleanup.push(() => g.remove())
    })

    hat('<svg viewBox="0 0 40 34" width="38" height="32"><path d="M6 25C9 12 17 3 29 4c4 .3 7 3 8 7-3-2-6-2-8 0-3 3-5 9-6 14z" fill="#E53935"/><path d="M29 4c4 .3 7 3 8 7-3-2-6-2-8 0z" fill="#C62828"/><rect x="3" y="23" width="24" height="7" rx="3.5" fill="#fff"/><circle cx="36" cy="12" r="4" fill="#fff"/></svg>')

    // Countdown to midnight on 1 January, then the greeting.
    chip('🎄', 'season.newyear', small => {
      const upd = () => {
        const now = new Date()
        const target = new Date(now.getFullYear() + (now.getMonth() === 11 ? 1 : 0), 0, 1)
        let s = Math.floor((target - now) / 1000)
        if (now.getMonth() !== 11 || s <= 0) { small.textContent = tr('season.ny.came') || ''; return }
        const d = Math.floor(s / 86400); s %= 86400
        const p = n => String(n).padStart(2, '0')
        small.textContent = (tr('season.ny.count') || '') + ' ' + d + ' ' + (tr('season.days') || '') + ' ' + p(Math.floor(s / 3600)) + ':' + p(Math.floor(s / 60) % 60) + ':' + p(s % 60)
      }
      upd()
      const id = setInterval(upd, 1000)
      cleanup.push(() => clearInterval(id))
    })
  }

  // ═══ Halloween ══════════════════════════════════════════════════════════
  if (season === 'halloween') {
    root.classList.add('ss-hw')
    const hero = document.querySelector('.hero')
    if (hero) {
      const moon = el('div', 'hw-moon')
      const web = el('div', 'hw-web', '<svg viewBox="0 0 200 200" width="200" height="200"><g fill="none" stroke="currentColor" stroke-width="1">'
        + [0, 15, 30, 45, 60, 75, 90].map(a => { const r = a * Math.PI / 180; return '<path d="M0 0L' + (200 * Math.cos(r)).toFixed(1) + ' ' + (200 * Math.sin(r)).toFixed(1) + '"/>' }).join('')
        + [40, 75, 110, 145, 180].map(R => {
          let d = ''
          for (let i = 0; i <= 6; i++) { const a = i * 15 * Math.PI / 180, b = (i + 1) * 15 * Math.PI / 180; if (i === 6) break; const mx = (R * 0.86) * Math.cos((a + b) / 2), my = (R * 0.86) * Math.sin((a + b) / 2); d += (i ? '' : 'M' + (R * Math.cos(a)).toFixed(1) + ' ' + (R * Math.sin(a)).toFixed(1)) + ' Q' + mx.toFixed(1) + ' ' + my.toFixed(1) + ' ' + (R * Math.cos(b)).toFixed(1) + ' ' + (R * Math.sin(b)).toFixed(1) }
          return '<path d="' + d + '"/>'
        }).join('') + '</g></svg>')
      const spider = el('div', 'hw-spider', '<i></i><svg viewBox="0 0 40 40" width="30" height="30"><g stroke="#1A1424" stroke-width="2" fill="none" stroke-linecap="round"><path d="M14 18l-8-6-4 4M14 21l-9-1-4 5M15 24l-7 5-2 6M26 18l8-6 4 4M26 21l9-1 4 5M25 24l7 5 2 6"/></g><ellipse cx="20" cy="22" rx="7" ry="8" fill="#1A1424"/><circle cx="20" cy="13" r="5" fill="#1A1424"/><circle cx="18" cy="12.5" r="1.2" fill="#FB923C"/><circle cx="22" cy="12.5" r="1.2" fill="#FB923C"/></svg>')
      const fog = el('div', 'hw-fog', '<i></i><i></i>')
      for (const e of [moon, web, spider, fog]) { e.setAttribute('aria-hidden', 'true'); hero.appendChild(e); cleanup.push(() => e.remove()) }
    }
    // Bats crossing the screen, flapping; a few rising embers.
    particles(
      (w, h, first) => {
        if (Math.random() < 0.55) {
          const dir = Math.random() < 0.5 ? 1 : -1, s = rnd(10, 26)
          return { bat: true, dir, s, x: first ? rnd(0, w) : (dir > 0 ? -60 : w + 60), y: rnd(70, h * 0.65), v: rnd(0.9, 2.2) * dir, ph: rnd(0, 6.28), f: rnd(0.012, 0.02) }
        }
        return { bat: false, x: rnd(0, w), y: first ? rnd(0, h) : h + 10, r: rnd(0.8, 2.2), v: rnd(0.2, 0.6), ph: rnd(0, 6.28), a: rnd(0.3, 0.8) }
      },
      (ctx, p, t, w, h) => {
        if (!p.bat) {
          p.y -= p.v
          p.x += Math.sin(t / 1600 + p.ph) * 0.3
          if (p.y < -10) return false
          ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, 6.283)
          ctx.fillStyle = 'rgba(251,146,60,' + (p.a * (0.6 + 0.4 * Math.sin(t / 400 + p.ph))) + ')'
          ctx.shadowColor = '#FB923C'; ctx.shadowBlur = 8; ctx.fill(); ctx.shadowBlur = 0
          return
        }
        p.x += p.v
        const y = p.y + Math.sin(t / 700 + p.ph) * 14
        if (p.x < -80 || p.x > w + 80) return false
        const flap = Math.sin(t * p.f * 6 + p.ph), s = p.s, wy = flap * s * 0.55
        ctx.save(); ctx.translate(p.x, y); ctx.scale(p.dir, 1)
        ctx.beginPath()
        ctx.moveTo(0, 0)
        ctx.quadraticCurveTo(-s * 0.45, -s * 0.2 - wy, -s, -wy * 0.9)
        ctx.quadraticCurveTo(-s * 0.75, s * 0.05, -s * 0.62, s * 0.18)
        ctx.quadraticCurveTo(-s * 0.4, s * 0.02, -s * 0.22, s * 0.24)
        ctx.quadraticCurveTo(-s * 0.1, s * 0.12, 0, s * 0.22)
        ctx.quadraticCurveTo(s * 0.1, s * 0.12, s * 0.22, s * 0.24)
        ctx.quadraticCurveTo(s * 0.4, s * 0.02, s * 0.62, s * 0.18)
        ctx.quadraticCurveTo(s * 0.75, s * 0.05, s, -wy * 0.9)
        ctx.quadraticCurveTo(s * 0.45, -s * 0.2 - wy, 0, 0)
        ctx.fillStyle = dark() ? '#05030A' : '#2A1F3D'
        ctx.strokeStyle = dark() ? 'rgba(167,139,250,.55)' : 'rgba(42,31,61,.6)'
        ctx.lineWidth = 0.8
        ctx.fill(); ctx.stroke()
        ctx.beginPath(); ctx.ellipse(0, s * 0.08, s * 0.12, s * 0.2, 0, 0, 6.283); ctx.fill()
        ctx.restore()
      },
      { per: 70, max: 26 },
    )
    hat('<svg viewBox="0 0 44 36" width="40" height="33"><path d="M11 25L21 2c1-2 3-2 4 0l4 9-5-2 4 16z" fill="#7C3AED"/><path d="M14 19h13l1 4H13z" fill="#F97316"/><ellipse cx="21" cy="26" rx="19" ry="5" fill="#5B21B6"/></svg>')
    chip('🎃', 'season.halloween')
  }

  // ═══ Easter ═════════════════════════════════════════════════════════════
  if (season === 'easter') {
    root.classList.add('ss-ea')
    const PETAL = ['#F9A8D4', '#FBCFE8', '#FDE68A', '#C4B5FD']
    particles(
      (w, h, first) => ({ x: rnd(0, w), y: first ? rnd(-h, h) : -20, s: rnd(4, 9), vy: rnd(0.4, 1.1), rot: rnd(0, 6.28), vr: rnd(-0.02, 0.02), ph: rnd(0, 6.28), c: PETAL[Math.floor(Math.random() * PETAL.length)] }),
      (ctx, p, t, w, h) => {
        p.y += p.vy; p.x += Math.sin(t / 1300 + p.ph) * 0.6; p.rot += p.vr
        if (p.y > h + 20) return false
        ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.rot)
        ctx.beginPath(); ctx.ellipse(0, 0, p.s * 0.55, p.s, 0, 0, 6.283)
        ctx.fillStyle = p.c; ctx.globalAlpha = 0.8; ctx.fill(); ctx.restore()
      },
      { per: 22, max: 60 },
    )
    chip('🐣', 'season.easter')
  }
})()
