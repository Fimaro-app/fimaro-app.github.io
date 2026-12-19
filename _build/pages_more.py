# Extra pages and home blocks. build.py calls setup(B) at import time and
# build_all(B) from main(); B is the build module (Page, head, nav, footer, …).
import json

from extras import E, GOATCOUNTER, SAVINGS_TOOLS, TESTIMONIALS
from guides import GUIDES
from landings import NEW_NICHES, _how as default_how
from landings_feat import FEATURE_PAGES
from landings_vs import VS_PAGES

TG = 'https://t.me/fimaroapp_official'
GH_RELEASES = 'https://github.com/Fimaro-App/fimaro-releases/releases'


def setup(B):
    for l in B.LANGS:
        B.SHARED[l].update(E[l])
    B.FEAT_ICONS.update({'sales': 'receipt', 'deliv': 'truck', 'tech': 'list', 'report': 'chart', 'pipe': 'kanban',
                         'pay': 'card', 'part': 'wallet', 'remind': 'bell', 'repeat': 'calendar', 'mail': 'file',
                         'shop': 'box'})


def all_niches(B):
    """(folder, name key, color) for every niche page, old and new."""
    return [(f, k, c) for f, k, _, c in B.NICHE_PAGES] + [(n['path'], n['name'], n['color']) for n in NEW_NICHES]


def feature_links():
    return [(f['path'], f['name']) for f in FEATURE_PAGES] + [(v['path'], v['name']) for v in VS_PAGES]


# ── Landing pages (new niches, features, comparisons) ─────────────────────
def visual(B, p, v):
    kind, stage = v[0], v[1]
    cls = ('stage ' + stage).strip()
    if kind == 'booking':
        return f'<div class="{cls}">{B.booking(p)}</div>' + B.float_card(p, 'f3', 'check', 'mint', 'mk.f3', 'mk.f3s')
    if kind == 'cal':
        return f'<div class="{cls}">{B.pay_calendar(p)}</div>' + B.float_card(p, 'f1', 'bell', 'amber', 'mk.f2', 'mk.f2s')
    if kind == 'inv':
        return f'<div class="{cls}">{B.invoice_doc(p)}</div>' + B.float_card(p, 'f1', 'check', 'mint', 'mk.f1', 'mk.f1s')
    if kind == 'kanban':
        return (f'<div class="{cls}">{B.kanban(p, ["mk.k.todo", "mk.k.doing", "mk.k.done"], v[2])}</div>'
                + B.float_card(p, 'f1', 'timer', 'violet', 'mk.timer', 'mk.timer.s'))
    return B.app_window(p) + B.float_card(p, 'f1', 'check', 'mint', 'mk.f1', 'mk.f1s')


def build_landing(B, pg):
    path = pg['path']
    depth = path.count('/') + 1
    data = {}
    for l in B.LANGS:
        d = dict(pg[l])
        name = B.SHARED[l].get(pg['name']) or B.NICHE_NAMES[l].get(pg['name'][3:], '')
        d['page.title'] = f"Fimaro — {name}: {d['hero.title1']} {d['hero.title2']}"
        for k, v in default_how(l, 'Fimaro').items():
            d.setdefault(k, v)
        d['page.desc'] = d['hero.sub']
        d['hero.title'] = f"{d['hero.title1']}<br><span class=\"grad\">{d['hero.title2']}</span>"
        for i, row in enumerate(pg.get('tbl', {}).get(l, [])):
            d[f'tbl.r{i}.a'], d[f'tbl.r{i}.b'], d[f'tbl.r{i}.c'] = row
        data[l] = d
    p = B.Page(data, depth)
    p.solo = False
    uk = p.T['uk']
    home = p.url('')
    o = [B.head(p, path + '/'), B.nav(p, False)]
    trust = [k for k in ('hero.trust1', 'hero.trust2', 'hero.trust3') if k in uk]
    o.append(f'''<main>
<section class="hero niche-hero" style="--c:{pg['color']}">
  <div class="wrap hero-grid">
    <div>
      <a class="crumb" href="{home}">{B.ic('back')}{p.t('nav.back')}</a><br>
      <span class="eyebrow"><span class="dot"></span>{p.t('hero.badge')}</span>
      {p.t('hero.title', 'h1')}
      {p.t('hero.sub', 'p', 'lead')}
      {B.dl_buttons(p)}
      {B.checks(p, trust)}
    </div>
    <div class="hero-visual">{visual(B, p, pg['visual'])}</div>
  </div>
</section>
''')
    feats = [k.split('.')[1] for k in uk if k.startswith('feat.') and k.endswith('.title')]
    cells = ''.join(f'<div class="cell{" dark" if i == 0 else ""} rv"><div class="ico">{B.ic(B.FEAT_ICONS.get(f, "check"))}</div>'
                    f'{p.t(f"feat.{f}.title", "h3")}{p.t(f"feat.{f}.desc", "p")}</div>' for i, f in enumerate(feats))
    o.append(f'''<section class="sec" id="features">
  <div class="wrap">
    <div class="head rv">{p.t('features.tag', 'span', 'eyebrow')}{p.t('features.title', 'h2')}{p.t('features.sub', 'p', 'lead')}</div>
    <div class="feat-grid n{len(feats)}">{cells}</div>
  </div>
</section>
''')
    if 'tbl' in pg:
        rows = ''.join(f'<tr>{p.t(f"tbl.r{i}.a", "th")}<td class="old">{B.ic("x")}{p.t(f"tbl.r{i}.b")}</td>'
                       f'<td class="new">{B.ic("check")}{p.t(f"tbl.r{i}.c")}</td></tr>' for i in range(len(pg['tbl']['uk'])))
        o.append(f'''<section class="sec sec-soft">
  <div class="wrap"><div class="vs-table rv"><table>
    <thead><tr><th></th>{p.t('tbl.h1', 'th')}{p.t('tbl.h2', 'th', 'fim')}</tr></thead>
    <tbody>{rows}</tbody></table></div></div>
</section>
''')
    o.append(f'''<section class="sec">
  <div class="wrap">
    <div class="head rv">{p.t('how.title', 'h2')}</div>
    <div class="steps">{''.join(f'<div class="step rv">{p.t(f"how.s{n}.title", "h3")}{p.t(f"how.s{n}.desc", "p")}</div>' for n in (1, 2, 3))}</div>
    <div class="steps-cta rv">{B.dl_buttons(p)}</div>
  </div>
</section>
''')
    o.append(B.pricing(p))
    pairs = [(f'faq.q{n}', f'faq.a{n}') for n in range(1, 5) if f'faq.q{n}' in uk]
    pairs += [('faq.data.q', 'faq.data.a'), ('faq.pay.q', 'faq.pay.a'), ('faq.cancel.q', 'faq.cancel.a')]
    o.append(B.faq(p, pairs))
    o.append(others_row(B, p, pg['kind'], path))
    o.append(B.cta(p, 'cta.title'))
    o.append('</main>\n')
    o.append(B.footer(p))
    o.append(B.tail(p))
    return ''.join(o)


def others_row(B, p, kind, current):
    if kind == 'niche':
        items = [(f, k, c) for f, k, c in all_niches(B) if f != current]
        title = 'others.title'
    else:
        items = [(f, k, '#6D4AFF') for f, k in feature_links() if f != current]
        title = 'others.feat'
    links = ''.join(f'<a href="{p.url(f + "/")}" style="--c:{c}"><i></i>{p.t(k)}</a>' for f, k, c in items)
    return f'<section class="sec-tight"><div class="wrap">{p.t(title, "h3", "others-h")}<div class="others">{links}</div></div></section>\n'


# ── Simple pages ───────────────────────────────────────────────────────────
def page(B, path, depth, title_key, desc_key):
    own = {l: {'page.title': E[l][title_key], 'page.desc': E[l][desc_key], 'cta.title': B.HOME[l]['cta.title']} for l in B.LANGS}
    p = B.Page(own, depth)
    p.solo = True
    return p


def sub_hero(B, p, tag, h1, sub):
    return f'''<section class="hero sub-hero">
  <div class="wrap narrow">
    <a class="crumb" href="{p.url('')}">{B.ic('back')}{p.t('lg.back')}</a><br>
    <span class="eyebrow"><span class="dot"></span>{p.t(tag)}</span>
    {p.t(h1, 'h1')}
    {p.t(sub, 'p', 'lead')}
  </div>
</section>
'''


def wrap_page(B, p, path, body, noindex=False):
    h = B.head(p, path)
    if noindex:
        h = h.replace('<meta name="viewport"', '<meta name="robots" content="noindex">\n<meta name="viewport"', 1)
    return h + B.nav(p, False) + '<main>' + body + '</main>\n' + B.footer(p) + B.tail(p)


def build_download(B):
    p = page(B, 'download/', 1, 'dlp.title', 'dlp.desc')
    req = ''.join(f'<li>{B.ic("check")}{p.t(f"dlp.req{i}")}</li>' for i in range(1, 5))
    steps = ''.join(f'<li>{p.t(f"dlp.s{i}")}</li>' for i in range(1, 5))
    plats = ''.join(f'<a class="plat" href="{GH_RELEASES}/latest" data-asset="{pat}"{f" data-not={chr(34)}{no}{chr(34)}" if no else ""}>{p.t(k)}</a>'
                    for k, pat, no in (('dlp.mac_a', 'arm64.dmg', ''), ('dlp.mac_i', '.dmg', 'arm64'),
                                       ('dlp.appimage', '.AppImage', ''), ('dlp.deb', '.deb', '')))
    body = sub_hero(B, p, 'foot.dl', 'dlp.h1', 'dlp.sub') + f'''<section class="sec-tight">
  <div class="wrap narrow">
    <div class="dl-card rv">
      <div class="dl-ico">{B.ic('windows')}</div>
      <div class="dl-txt">{p.t('dlp.win', 'h3')}{p.t('dlp.win.s', 'p')}<div class="dl-meta"></div></div>
      <a class="btn btn-primary" href="{B.RELEASES}" data-dl>{B.ic('windows')}{p.t('dlp.btn')}</a>
    </div>
    <div class="two">
      <div class="box rv">{p.t('dlp.req', 'h3')}<ul class="ticks">{req}</ul></div>
      <div class="box rv">{p.t('dlp.how', 'h3')}<ol class="nums">{steps}</ol></div>
    </div>
    <div class="two">
      <div class="box rv" id="why">{p.t('dlp.why', 'h3')}{p.t('dlp.why.a', 'p')}</div>
      <div class="box rv">{p.t('dlp.upd', 'h3')}{p.t('dlp.upd.a', 'p')}</div>
    </div>
    <div class="box rv">{p.t('dlp.other', 'h3')}{p.t('dlp.other.s', 'p')}<div class="plats">{plats}</div>
      <a class="more-link" href="{GH_RELEASES}" target="_blank" rel="noopener">{p.t('dlp.all')} {B.ic('arrow')}</a></div>
  </div>
</section>
'''
    return wrap_page(B, p, 'download/', body)


def build_security(B):
    p = page(B, 'security/', 1, 'sec.title', 'sec.desc')
    icons = ['shield', 'lock', 'key', 'monitor', 'users', 'key', 'file', 'shield']
    cards = ''.join(f'<div class="cell rv"><div class="ico">{B.ic(icons[i - 1])}</div>{p.t(f"sec.c{i}.t", "h3")}{p.t(f"sec.c{i}.d", "p")}</div>'
                    for i in range(1, 9))
    body = sub_hero(B, p, 'sec.tag', 'sec.h1', 'sec.sub') + f'''<section class="sec-tight">
  <div class="wrap"><div class="feat-grid">{cards}</div>
  <p class="center"><a class="more-link" href="{p.url('privacy/')}">{p.t('sec.more')} {B.ic('arrow')}</a></p></div>
</section>
''' + B.cta(p, 'cta.title')
    return wrap_page(B, p, 'security/', body)


def build_roadmap(B):
    p = page(B, 'roadmap/', 1, 'rm.title', 'rm.desc')
    cols = [('rm.now', 'now', ['rm.n1', 'rm.n2']), ('rm.next', 'next', ['rm.x1', 'rm.x2', 'rm.x3']), ('rm.later', 'later', ['rm.l1', 'rm.l2', 'rm.l3'])]
    html_cols = ''.join(f'<div class="rm-col {c} rv"><h3><i></i>{p.t(t)}</h3>' + ''.join(f'<div class="rm-card">{p.t(k)}</div>' for k in ks) + '</div>'
                        for t, c, ks in cols)
    body = sub_hero(B, p, 'rm.tag', 'rm.h1', 'rm.sub') + f'''<section class="sec-tight">
  <div class="wrap"><div class="rm">{html_cols}</div>
  <p class="center"><a class="btn btn-accent" href="{TG}" target="_blank" rel="noopener">{B.ic('telegram')}{p.t('rm.vote')}</a></p>
  {p.t('rm.note', 'p', 'center muted small-note')}</div>
</section>
'''
    return wrap_page(B, p, 'roadmap/', body)


def build_changelog(B):
    p = page(B, 'changelog/', 1, 'cl.title', 'cl.desc')
    for k in ('cl.empty', 'cl.err'):
        p.raw(k)
    body = sub_hero(B, p, 'cl.tag', 'cl.h1', 'cl.sub') + f'''<section class="sec-tight">
  <div class="wrap narrow">
    <div class="changelog" data-changelog>{p.t('cl.loading', 'p', 'muted')}</div>
    <p class="center"><a class="more-link" href="{GH_RELEASES}" target="_blank" rel="noopener">{p.t('cl.all')} {B.ic('arrow')}</a></p>
  </div>
</section>
'''
    return wrap_page(B, p, 'changelog/', body)


def build_guides_index(B):
    p = page(B, 'guides/', 1, 'gd.title', 'gd.desc')
    cards = ''.join(f'''<a class="guide rv" href="{slug}/" lang="uk"><h3>{t}</h3><p>{d}</p><span class="go">{p.t('gd.read')} · {m} хв {B.ic('arrow')}</span></a>'''
                    for slug, t, d, m, _, _ in GUIDES)
    body = sub_hero(B, p, 'gd.tag', 'gd.h1', 'gd.sub') + f'''<section class="sec-tight">
  <div class="wrap">{p.t('gd.note', 'p', 'center muted small-note')}<div class="guides">{cards}</div></div>
</section>
'''
    return wrap_page(B, p, 'guides/', body)


def build_guide(B, g):
    slug, title, desc, mins, feature, html_ = g
    own = {l: {'page.title': f'{title} — Fimaro', 'page.desc': desc} for l in B.LANGS}
    p = B.Page(own, 2)
    p.solo = True
    feat = next(f for f in FEATURE_PAGES if f['path'] == feature)
    body = f'''<section class="sec-tight article-sec">
  <div class="wrap narrow">
    <a class="crumb" href="../">{B.ic('back')}{p.t('gd.back')}</a>
    <article class="article" lang="uk">
      <h1>{title}</h1>
      <p class="article-meta">{mins} хв читання · {p.t('gd.note')}</p>
      {html_}
    </article>
    <div class="article-cta rv">{p.t('gd.cta', 'b')}<a class="btn btn-primary" href="{p.url(feature + '/')}">{p.t(feat['name'])} {B.ic('arrow')}</a></div>
  </div>
</section>
'''
    return wrap_page(B, p, f'guides/{slug}/', body)


def build_404(B):
    own = {l: {'page.title': E[l]['nf.title'], 'page.desc': E[l]['nf.sub']} for l in B.LANGS}
    p = B.Page(own, 0)
    p.solo = True
    p.abs = True
    links = ''.join(f'<a href="{p.url(f + "/")}"><i></i>{p.t(k)}</a>' for f, k in
                    [('download', 'foot.dl'), ('features/invoices', 'fx.invoices'), ('features/booking', 'fx.booking'), ('guides', 'foot.guides')])
    body = f'''<section class="hero sub-hero nf">
  <div class="wrap narrow center">
    <div class="nf-code">404</div>
    {p.t('nf.h1', 'h1')}
    {p.t('nf.sub', 'p', 'lead')}
    <div class="hero-cta" style="justify-content:center"><a class="btn btn-primary" href="/">{p.t('nf.home')}</a></div>
    <div class="others" style="justify-content:center;margin-top:28px">{links}</div>
  </div>
</section>
'''
    return wrap_page(B, p, '404.html', body, noindex=True)


# ── Home blocks ────────────────────────────────────────────────────────────
def savings_block(B, p):
    rows = ''.join(f'''<label class="calc-row"><input type="checkbox" data-tool{" checked" if on else ""}><span class="calc-name">{p.t(k)}</span>
      <span class="calc-price"><input type="number" min="0" step="10" value="{v}" inputmode="numeric" aria-label="₴"><small>{p.t('sv.seat')}</small></span></label>'''
                   for k, v, on in SAVINGS_TOOLS)
    # data-seats: the smallest team in the range — per-person prices are
    # multiplied by it, so the estimate never overstates the saving.
    team = ''.join(f'<option value="{v}" data-seats="{n}">{t}</option>' for v, n, t in ((1, 1, '1'), (5, 2, '2–5'), (15, 6, '6–15'), (30, 16, '16–30')))
    p.raw('sv.nosave')
    prices = json.dumps({1: B.PLANS['pro']['m'], 5: B.PLANS['business']['m'], 15: B.PLANS['holding']['m'], 30: B.PLANS['enterprise']['m']})
    names = json.dumps({1: 'PRO', 5: 'BUSINESS', 15: 'HOLDING', 30: 'ENTERPRISE'})
    return f'''<section class="sec" id="savings">
  <div class="wrap">
    <div class="head rv">{p.t('sv.tag', 'span', 'eyebrow')}{p.t('sv.title', 'h2')}{p.t('sv.sub', 'p', 'lead')}</div>
    <div class="calc rv" data-calc data-prices='{prices}' data-names='{names}'>
      <div class="calc-list">{rows}
        <label class="calc-row team"><span class="calc-name">{p.t('sv.team')}</span><select data-team>{team}</select></label>
        {p.t('sv.hint', 'p', 'muted calc-hint')}
      </div>
      <div class="calc-out">
        <div class="co"><small>{p.t('sv.now')}</small><b data-now>₴0</b><small>{p.t('sv.mo')}</small></div>
        <div class="co"><small>{p.t('sv.fim')}</small><b data-fim>₴299</b><small><span data-plan>PRO</span> · {p.t('sv.mo')}</small></div>
        <div class="co big"><small>{p.t('sv.save')}</small><b data-save>₴0</b></div>
        <a class="btn btn-accent" href="{B.RELEASES}" data-dl>{B.ic('windows')}{p.t('btn.download')}</a>
      </div>
    </div>
  </div>
</section>
'''


def quiz_block(B, p):
    def q(n, opts):
        return (f'<div class="qz-q" data-q="{n}">{p.t(f"qz.q{n}", "h3")}<div class="qz-opts">'
                + ''.join(f'<button type="button" data-v="{v}">{p.t(k)}</button>' for v, k in opts) + '</div></div>')
    prices = json.dumps({k: v['m'] for k, v in B.PLANS.items()})
    for k in ('qz.why.free', 'qz.why.pro', 'qz.why.business', 'qz.why.holding', 'qz.why.enterprise'):
        p.raw(k)
    return f'''<section class="sec-tight" id="pick">
  <div class="wrap">
    <div class="quiz rv" data-quiz data-prices='{prices}'>
      <div class="qz-head">{p.t('qz.tag', 'span', 'eyebrow')}{p.t('qz.title', 'h2')}{p.t('qz.sub', 'p', 'lead')}</div>
      <div class="qz-body">
        {q(1, ((1, 'qz.q1a'), (5, 'qz.q1b'), (15, 'qz.q1c'), (30, 'qz.q1d')))}
        {q(2, ((1, 'qz.q2a'), (2, 'qz.q2b'), (10, 'qz.q2c'), (25, 'qz.q2d')))}
        {q(3, ((0, 'qz.q3a'), (1, 'qz.q3b')))}
      </div>
      <div class="qz-res" hidden>
        <div>{p.t('qz.res', 'small')}<b data-plan></b><span data-price></span><p data-why></p></div>
        <div class="qz-act"><a class="btn btn-primary" href="{B.RELEASES}" data-dl>{B.ic('windows')}{p.t('qz.go')}</a>
          <button type="button" class="btn btn-ghost" data-reset>{p.t('qz.again')}</button></div>
      </div>
    </div>
  </div>
</section>
'''


def reviews_block(B, p):
    if not TESTIMONIALS:
        return ''
    for i, r in enumerate(TESTIMONIALS):
        for l in B.LANGS:
            p.T[l][f'rv.{i}.text'] = r['text'][l]
            p.T[l][f'rv.{i}.role'] = r['role'][l]
    cards = ''.join(f'''<figure class="review rv"><blockquote>{p.t(f"rv.{i}.text")}</blockquote><figcaption>
      {f'<img src="{p.url(r["photo"])}" alt="" width="44" height="44">' if r.get('photo') else ''}<b>{r['name']}</b>{p.t(f"rv.{i}.role", "small")}</figcaption></figure>'''
                    for i, r in enumerate(TESTIMONIALS))
    return f'''<section class="sec" id="reviews"><div class="wrap">
  <div class="head rv">{p.t('rv.tag', 'span', 'eyebrow')}{p.t('rv.title', 'h2')}</div><div class="reviews">{cards}</div></div></section>
'''


def niche_chips(B, p):
    items = [(n['path'], n['name'], n['color']) for n in NEW_NICHES]
    return '<div class="others" style="justify-content:center;margin-top:22px">' + ''.join(
        f'<a href="{f}/" style="--c:{c}"><i></i>{p.t(k)}</a>' for f, k, c in items) + '</div>'


# ── Shared chrome additions ───────────────────────────────────────────────
def tail_extra(B, p):
    fab = f'<a class="tg-fab" href="{TG}" target="_blank" rel="noopener" aria-label="Telegram">{B.ic("telegram")}{p.t("fab")}</a>\n'
    gc = (f'<script data-goatcounter="https://{GOATCOUNTER}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>\n'
          if GOATCOUNTER else '')
    return fab + gc


def footer_cols(B, p):
    home = p.url('') or './'
    far = home if p.solo else ''
    prod = [(f'{home}#features', 'foot.f1'), (f'{far}#pricing', 'foot.f2'), (f'{far}#faq', 'foot.f3'),
            (p.url('download/'), 'foot.dl'), (p.url('changelog/'), 'foot.changelog'), (p.url('roadmap/'), 'foot.roadmap'),
            (p.url('security/'), 'foot.security')]
    feats = [(p.url(f + '/'), k) for f, k in feature_links()]
    niches = [(p.url(f + '/'), k) for f, k, _ in all_niches(B)]
    res = [(p.url('guides/'), 'foot.guides')]

    def col(h, items, extra=''):
        return f'<div><h4>{p.t(h)}</h4><ul>' + ''.join(f'<li><a href="{u}">{p.t(k)}</a></li>' for u, k in items) + extra + '</ul></div>'
    social = ''.join(f'<li><a href="{u}" target="_blank" rel="noopener">{n}</a></li>' for u, n in
                     ((TG, 'Telegram'), ('https://www.instagram.com/fimaro.app/', 'Instagram'), ('https://x.com/fimaroapp', 'X'),
                      ('https://www.threads.com/@fimaro.app', 'Threads'), ('https://www.tiktok.com/@fimaro.app', 'TikTok')))
    return col('foot.product', prod) + col('foot.features', feats) + col('foot.niches', niches) + col('foot.res', res, social)


# ── Everything ─────────────────────────────────────────────────────────────
def build_all(B):
    urls = []
    for pg in NEW_NICHES + FEATURE_PAGES + VS_PAGES:
        B.write(pg['path'] + '/index.html', build_landing(B, pg))
        urls.append(pg['path'] + '/')
    for path, fn in (('download', build_download), ('security', build_security), ('roadmap', build_roadmap),
                     ('changelog', build_changelog), ('guides', build_guides_index)):
        B.write(path + '/index.html', fn(B))
        urls.append(path + '/')
    for g in GUIDES:
        B.write(f'guides/{g[0]}/index.html', build_guide(B, g))
        urls.append(f'guides/{g[0]}/')
    B.write('404.html', build_404(B))
    return urls
