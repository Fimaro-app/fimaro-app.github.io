# Home block "Fimaro adapts to your industry": pick a niche, the module grid
# below lights up the modules that niche switches on. The sets are copied from
# the app (src/core/profession-config.js, without dashboard/notes/support):
# update them here when the app's niche presets change.
import json

NICHE_MODULES = {
    'salon': ['clients', 'appointments', 'services', 'cashbook', 'bank', 'payroll', 'prro', 'warehouse', 'hr', 'payment-calendar', 'reports'],
    'fop': ['clients', 'invoices', 'contracts', 'cashbook', 'bank', 'payroll', 'prro', 'tax-calendar', 'payment-calendar', 'currency', 'passwords', 'documents', 'reports', 'tax-reports'],
    'freelance': ['pipeline', 'clients', 'projects', 'invoices', 'contracts', 'cashbook', 'bank', 'tasks', 'timer', 'portfolio', 'payment-calendar', 'passwords', 'documents', 'reports'],
    'it': ['pipeline', 'clients', 'projects', 'invoices', 'contracts', 'cashbook', 'bank', 'tasks', 'timer', 'hr', 'payroll', 'payment-calendar', 'passwords', 'documents', 'reports'],
    'smm': ['clients', 'content-plan', 'accounts', 'invoices', 'cashbook', 'bank', 'tasks', 'passwords', 'reports'],
    'sto': ['clients', 'appointments', 'services', 'invoices', 'cashbook', 'bank', 'warehouse', 'hr', 'payroll', 'prro', 'payment-calendar', 'documents', 'reports'],
    'dental': ['clients', 'appointments', 'services', 'invoices', 'cashbook', 'bank', 'hr', 'payroll', 'prro', 'payment-calendar', 'tasks', 'documents', 'reports'],
    'fitness': ['clients', 'appointments', 'services', 'cashbook', 'bank', 'hr', 'payroll', 'prro', 'payment-calendar', 'tasks', 'documents', 'reports'],
    'restaurant': ['sales', 'delivery', 'tech-maps', 'warehouse', 'cashbook', 'bank', 'hr', 'payroll', 'prro', 'currency', 'documents', 'tax-calendar', 'tax-reports', 'payment-calendar'],
    'photographer': ['pipeline', 'clients', 'projects', 'invoices', 'contracts', 'cashbook', 'bank', 'tasks', 'timer', 'portfolio', 'payment-calendar', 'reports'],
    'atelier': ['pipeline', 'clients', 'projects', 'invoices', 'contracts', 'cashbook', 'bank', 'tasks', 'timer', 'portfolio', 'warehouse', 'tech-maps', 'payment-calendar', 'reports'],
}

# id, icon, uk, ru, en — in display order (grouped: clients, work, money, team, goods, other)
MODULES = [
    ('clients', 'users', 'Клієнти', 'Клиенты', 'Clients'),
    ('pipeline', 'kanban', 'Воронка угод', 'Воронка сделок', 'Deal pipeline'),
    ('appointments', 'calendar', 'Онлайн-запис', 'Онлайн-запись', 'Online booking'),
    ('services', 'list', 'Послуги й ціни', 'Услуги и цены', 'Services & prices'),
    ('projects', 'kanban', 'Проєкти', 'Проекты', 'Projects'),
    ('tasks', 'tasks', 'Задачі', 'Задачи', 'Tasks'),
    ('timer', 'timer', 'Таймер', 'Таймер', 'Time tracking'),
    ('content-plan', 'calendar', 'Контент-план', 'Контент-план', 'Content plan'),
    ('accounts', 'key', 'Акаунти клієнтів', 'Аккаунты клиентов', 'Client accounts'),
    ('portfolio', 'image', 'Портфоліо', 'Портфолио', 'Portfolio'),
    ('invoices', 'file', 'Рахунки й акти', 'Счета и акты', 'Invoices & acts'),
    ('contracts', 'file', 'Договори', 'Договоры', 'Contracts'),
    ('cashbook', 'wallet', 'Каса', 'Касса', 'Cash book'),
    ('bank', 'card', 'Банк', 'Банк', 'Bank'),
    ('payment-calendar', 'calendar', 'Календар платежів', 'Календарь платежей', 'Payment calendar'),
    ('prro', 'receipt', 'ПРРО', 'ПРРО', 'Fiscal receipts'),
    ('tax-calendar', 'bell', 'Податковий календар', 'Налоговый календарь', 'Tax calendar'),
    ('tax-reports', 'chart', 'Податкова звітність', 'Налоговая отчётность', 'Tax reports'),
    ('currency', 'wallet', 'Валюти', 'Валюты', 'Currencies'),
    ('hr', 'idcard', 'Персонал', 'Персонал', 'Staff'),
    ('payroll', 'wallet', 'Зарплата', 'Зарплата', 'Payroll'),
    ('sales', 'receipt', 'Каса продажів', 'Касса продаж', 'Point of sale'),
    ('warehouse', 'box', 'Склад', 'Склад', 'Inventory'),
    ('tech-maps', 'list', 'Техкарти', 'Техкарты', 'Recipe cards'),
    ('delivery', 'truck', 'Доставка', 'Доставка', 'Delivery'),
    ('documents', 'file', 'Документи', 'Документы', 'Documents'),
    ('passwords', 'lock', 'Паролі', 'Пароли', 'Passwords'),
    ('reports', 'chart', 'Аналітика', 'Аналитика', 'Analytics'),
]

TEXT = {
    'uk': {'season.newyear': 'Щасливих свят!', 'season.halloween': 'Щасливого Хелловіну!', 'season.easter': 'Христос воскрес!', 'season.off': 'Вимкнути святкове оформлення', 'season.ny.count': 'До Нового року:', 'season.ny.came': 'Нехай рік буде прибутковим!', 'season.days': 'дн', 'season.ea.count': 'До Великодня:', 'season.ea.reply': 'Воістину воскрес!',
           'xm.count': 'модулів увімкнеться', 'xm.go': 'Детальніше про нішу', 'xm.hint': 'Решту модулів можна ввімкнути будь-коли в налаштуваннях.'},
    'ru': {'season.newyear': 'Счастливых праздников!', 'season.halloween': 'Счастливого Хеллоуина!', 'season.easter': 'Христос воскресе!', 'season.off': 'Выключить праздничное оформление', 'season.ny.count': 'До Нового года:', 'season.ny.came': 'Пусть год будет прибыльным!', 'season.days': 'дн', 'season.ea.count': 'До Пасхи:', 'season.ea.reply': 'Воистину воскресе!',
           'xm.count': 'модулей включится', 'xm.go': 'Подробнее о нише', 'xm.hint': 'Остальные модули можно включить в любой момент в настройках.'},
    'en': {'season.newyear': 'Happy holidays!', 'season.halloween': 'Happy Halloween!', 'season.easter': 'Happy Easter!', 'season.off': 'Turn off holiday decorations', 'season.ny.count': 'New Year in', 'season.ny.came': 'Here’s to a profitable year!', 'season.days': 'd', 'season.ea.count': 'Easter in', 'season.ea.reply': 'He is risen indeed!',
           'xm.count': 'modules switch on', 'xm.go': 'More about this industry', 'xm.hint': 'Any other module can be switched on later in settings.'},
}


def setup(B):
    for i, l in enumerate(B.LANGS):
        B.SHARED[l].update(TEXT[l])
        for m in MODULES:
            B.SHARED[l]['xm.m.' + m[0]] = m[2 + i]


NEW_ICONS = {'sto': 'truck', 'dental': 'shield', 'fitness': 'timer', 'restaurant': 'receipt', 'photographer': 'image', 'atelier': 'list'}


def explorer_block(B, p, niches):
    """niches: [(folder, name key, icon, color)], first one selected."""
    first = niches[0][0]
    tabs = ''.join(
        f'<button type="button" role="tab" class="xm-tab{" on" if f == first else ""}" aria-selected="{"true" if f == first else "false"}" '
        f'data-niche="{f}" style="--c:{c}"><span class="xm-dot">{B.ic(i)}</span>{p.t(k)}</button>'
        for f, k, i, c in niches)
    on = set(NICHE_MODULES[first])
    tiles = ''.join(
        f'<div class="xm-mod{" on" if mid in on else ""}" data-mod="{mid}">{B.ic(icon)}{p.t("xm.m." + mid)}</div>'
        for mid, icon, *_ in MODULES)
    data = json.dumps({f: NICHE_MODULES[f] for f, *_ in niches}, separators=(',', ':'))
    return f'''<div class="xm rv" data-explorer data-mods='{data}'>
  <div class="xm-tabs" role="tablist">{tabs}</div>
  <div class="xm-grid">{tiles}</div>
  <div class="xm-foot">
    <div><b data-xm-count>{len(on)}</b> {p.t('xm.count')}<br>{p.t('xm.hint', 'small')}</div>
    <div class="xm-act"><a class="btn btn-ghost" data-xm-link href="{first}/">{p.t('xm.go')}{B.ic('arrow')}</a>
      <a class="btn btn-primary" href="{B.RELEASES}" data-dl>{B.ic('windows')}{p.t('btn.download')}</a></div>
  </div>
</div>'''
