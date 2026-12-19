#!/usr/bin/env python3
"""Builds the Fimaro site: index.html + one page per niche.

    python _build/build.py

Copy lives in content.py (home + shared) and niches/*.json (niche pages);
every text node carries data-i18n so assets/site.js can switch uk/ru/en.
GitHub Pages (Jekyll) does not publish folders that start with "_".
"""
import html
import io
import json
import os
import sys

from content import HOME, NICHE_LIST, NICHE_NAMES, PLANS, SHARED

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE_URL = 'https://fimaro-app.github.io/'
RELEASES = 'https://github.com/Fimaro-App/fimaro-releases/releases/latest'
LANGS = ('uk', 'ru', 'en')

# ── Icons (Lucide-style, 24px, currentColor) ─────────────────────────────
_P = {
    'check': '<path d="M20 6 9 17l-5-5"/>',
    'x': '<path d="M18 6 6 18M6 6l12 12"/>',
    'arrow': '<path d="M5 12h14M12 5l7 7-7 7"/>',
    'back': '<path d="M19 12H5M12 19l-7-7 7-7"/>',
    'windows': '<path fill="currentColor" stroke="none" d="M3 5.6 10.2 4.6v6.9H3zM11.1 4.5 21 3.1v8.4h-9.9zM3 12.5h7.2v6.9L3 18.4zM11.1 12.5H21v8.4l-9.9-1.4z"/>',
    'users': '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>',
    'file': '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M16 13H8M16 17H8M10 9H8"/>',
    'wallet': '<path d="M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1"/><path d="M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4"/>',
    'calendar': '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
    'kanban': '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M8 7v7M12 7v4M16 7v9"/>',
    'box': '<path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/><path d="m3.3 7 8.7 5 8.7-5M12 22V12"/>',
    'shield': '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
    'lock': '<rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
    'key': '<circle cx="7.5" cy="15.5" r="5.5"/><path d="m21 2-9.6 9.6M15.5 7.5l3 3L22 7l-3-3"/>',
    'monitor': '<rect x="2" y="3" width="20" height="14" rx="2"/><path d="M8 21h8M12 17v4"/>',
    'timer': '<path d="M10 2h4M12 14l3-3"/><circle cx="12" cy="14" r="8"/>',
    'receipt': '<path d="M4 2v20l2-1 2 1 2-1 2 1 2-1 2 1 2-1 2 1V2l-2 1-2-1-2 1-2-1-2 1-2-1-2 1Z"/><path d="M16 8h-6a2 2 0 1 0 0 4h4a2 2 0 1 1 0 4H8M12 17.5v-11"/>',
    'idcard': '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="2"/><path d="M15 8h2M15 12h2M7 16h10"/>',
    'list': '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>',
    'tasks': '<path d="m9 11 3 3L22 4"/><path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/>',
    'image': '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.09-3.09a2 2 0 0 0-2.82 0L6 21"/>',
    'truck': '<path d="M14 18V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v11a1 1 0 0 0 1 1h2M15 18H9M19 18h2a1 1 0 0 0 1-1v-3.65a1 1 0 0 0-.22-.62l-3.48-4.35A1 1 0 0 0 17.52 8H14"/><circle cx="17" cy="18" r="2"/><circle cx="7" cy="18" r="2"/>',
    'chart': '<path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-3 3"/>',
    'bell': '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/>',
    'sparkle': '<path d="M12 3l1.9 5.6L19.5 10l-5.6 1.9L12 17.5l-1.9-5.6L4.5 10l5.6-1.4z"/><path d="M19 17v4M17 19h4"/>',
    'laptop': '<path d="M20 16V7a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v9m16 0H4m16 0 1.28 2.55a1 1 0 0 1-.9 1.45H3.62a1 1 0 0 1-.9-1.45L4 16"/>',
    'megaphone': '<path d="m3 11 18-5v12L3 14v-3z"/><path d="M11.6 16.8a3 3 0 1 1-5.8-1.6"/>',
    'calc': '<rect x="4" y="2" width="16" height="20" rx="2"/><path d="M8 6h8M8 10h.01M12 10h.01M16 10h.01M8 14h.01M12 14h.01M16 14h.01M8 18h.01M12 18h4"/>',
    'card': '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/>',
    'telegram': '<path fill="currentColor" stroke="none" d="M21.9 4.3 18.6 20c-.2 1-.9 1.3-1.7.8l-5-3.7-2.4 2.3c-.3.3-.5.5-1 .5l.4-5.1 9.2-8.3c.4-.4-.1-.6-.6-.2L6.2 13.5 1.3 12c-1-.3-1-1 .2-1.5l19-7.3c.9-.3 1.6.2 1.4 1.1z"/>',
    'instagram': '<rect x="2" y="2" width="20" height="20" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.5 6.5h.01"/>',
    'xlogo': '<path fill="currentColor" stroke="none" d="M17.75 3h3.07l-6.7 7.66L22 21h-6.17l-4.83-6.32L5.47 21H2.4l7.17-8.2L2 3h6.33l4.37 5.77zm-1.08 16.18h1.7L7.4 4.73H5.58z"/>',
    'threads': '<path d="M19 7.5C17.7 4.5 15.2 3 12 3 7 3 4 6.5 4 12s3 9 8 9c4 0 7-2.4 7-6 0-3-2.2-4.8-5.6-4.8-3 0-4.6 1.6-4.6 3.4 0 1.8 1.5 3 3.4 3 3 0 4.3-2.3 4.3-6.6"/>',
    'tiktok': '<path fill="currentColor" stroke="none" d="M16.6 5.8A4.3 4.3 0 0 1 15.5 3h-3.1v12.4a2.6 2.6 0 1 1-2.6-2.6c.3 0 .5 0 .8.1V9.7a5.7 5.7 0 1 0 4.9 5.7V9.1a7.3 7.3 0 0 0 4.3 1.4V7.4a4.3 4.3 0 0 1-3.2-1.6z"/>',
    'github': '<path fill="currentColor" stroke="none" d="M12 2a10 10 0 0 0-3.16 19.49c.5.09.68-.22.68-.48v-1.7c-2.78.6-3.37-1.34-3.37-1.34-.45-1.16-1.1-1.47-1.1-1.47-.91-.62.07-.6.07-.6 1 .07 1.53 1.03 1.53 1.03.89 1.53 2.34 1.09 2.91.83.09-.65.35-1.09.63-1.34-2.22-.25-4.56-1.11-4.56-4.94 0-1.09.39-1.98 1.03-2.68-.1-.25-.45-1.27.1-2.65 0 0 .84-.27 2.75 1.02a9.6 9.6 0 0 1 5 0c1.91-1.29 2.75-1.02 2.75-1.02.55 1.38.2 2.4.1 2.65.64.7 1.03 1.59 1.03 2.68 0 3.84-2.34 4.69-4.57 4.94.36.31.68.92.68 1.85v2.75c0 .27.18.58.69.48A10 10 0 0 0 12 2z"/>',
}


def ic(name):
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + _P[name] + '</svg>')


# ── Mockup copy (demo data inside the product illustrations) ─────────────
MOCK = {
 'uk': {
  'mk.side.1': 'Дашборд', 'mk.side.2': 'Клієнти', 'mk.side.3': 'Рахунки', 'mk.side.4': 'Каса', 'mk.side.5': 'Календар платежів', 'mk.side.6': 'Задачі', 'mk.side.7': 'Склад', 'mk.side.8': 'Команда',
  'mk.biz': 'Студія «Лінія»', 'mk.h': 'Огляд', 'mk.month': 'Грудень',
  'mk.k1': 'Дохід за місяць', 'mk.k2': 'Чекає оплати', 'mk.k3': 'Клієнтів', 'mk.k1d': '+18% до листопада', 'mk.k2d': '3 рахунки', 'mk.k3d': '+9 нових',
  'mk.r1': 'Рахунок #0142 · ТОВ «Вектор»', 'mk.r2': 'Рахунок #0141 · Олена Коваль', 'mk.r3': 'Рахунок #0139 · ФОП Мельник', 'mk.r1d': 'сьогодні', 'mk.r2d': 'до 22.12', 'mk.r3d': 'прострочено 4 дні',
  'mk.paid': 'Оплачено', 'mk.wait': 'Чекає', 'mk.late': 'Борг', 'mk.part': 'Частково',
  'mk.f1': 'Оплату отримано', 'mk.f1s': '#0142 · ₴12 400 · Monobank', 'mk.f2': 'ЄСВ через 3 дні', 'mk.f2s': 'Податковий календар', 'mk.f3': 'Новий онлайн-запис', 'mk.f3s': 'Олена · пт, 14:30',
  'mk.inv': 'Рахунок', 'mk.inv.n': '№ 0142 від 18.12.2026', 'mk.inv.from': 'Від', 'mk.inv.to': 'Кому', 'mk.inv.fromv': 'ФОП Ткаченко О.', 'mk.inv.tov': 'ТОВ «Вектор»',
  'mk.inv.l1': 'Дизайн лендингу', 'mk.inv.l2': 'Адаптив під мобільні', 'mk.inv.l3': 'Супровід, грудень', 'mk.inv.total': 'До сплати', 'mk.inv.pay': 'Оплатити через Monobank', 'mk.stamp': 'ОПЛАЧЕНО',
  'mk.rem': 'Нагадування надіслано', 'mk.rem.s': 'ФОП Мельник · #0139',
  'mk.cal': 'Календар платежів', 'mk.cal.s': 'наступні 30 днів',
  'mk.c1': 'Оплата від ТОВ «Вектор»', 'mk.c1s': 'рахунок #0141', 'mk.c2': 'ЄСВ за IV квартал', 'mk.c2s': 'податок', 'mk.c3': 'Зарплата команді', 'mk.c3s': '3 співробітники', 'mk.c4': 'Оренда офісу', 'mk.c4s': 'регулярний платіж',
  'mk.soon': 'через 3 дні', 'mk.today': 'сьогодні', 'mk.ok': 'заплановано', 'mk.lateC': 'прострочено',
  'mk.dec': 'гру', 'mk.jan': 'січ',
  'mk.book.n': 'Студія краси «Лінія»', 'mk.book.s': 'Манікюр + покриття · 90 хв', 'mk.book.btn': 'Записатися на пт, 14:30',
  'mk.d1': 'Пн', 'mk.d2': 'Вт', 'mk.d3': 'Ср', 'mk.d4': 'Чт', 'mk.d5': 'Пт',
  'mk.k.todo': 'Заплановано', 'mk.k.doing': 'В роботі', 'mk.k.done': 'Готово',
  'mk.it.1': 'Онбординг клієнта', 'mk.it.2': 'API оплат', 'mk.it.3': 'Редизайн кабінету', 'mk.it.4': 'Фікс експорту PDF', 'mk.it.5': 'Реліз 2.4',
  'mk.smm.todo': 'Чернетка', 'mk.smm.doing': 'На узгодженні', 'mk.smm.done': 'Опубліковано',
  'mk.smm.1': 'Reels: новинки грудня', 'mk.smm.2': 'Сторіз: розіграш', 'mk.smm.3': 'Пост: кейс клієнта', 'mk.smm.4': 'Карусель: 5 порад', 'mk.smm.5': 'Анонс акції',
  'mk.timer': 'Таймер · Редизайн кабінету', 'mk.timer.s': '2 год 14 хв сьогодні',
 },
 'ru': {
  'mk.side.1': 'Дашборд', 'mk.side.2': 'Клиенты', 'mk.side.3': 'Счета', 'mk.side.4': 'Касса', 'mk.side.5': 'Календарь платежей', 'mk.side.6': 'Задачи', 'mk.side.7': 'Склад', 'mk.side.8': 'Команда',
  'mk.biz': 'Студия «Линия»', 'mk.h': 'Обзор', 'mk.month': 'Декабрь',
  'mk.k1': 'Доход за месяц', 'mk.k2': 'Ждёт оплаты', 'mk.k3': 'Клиентов', 'mk.k1d': '+18% к ноябрю', 'mk.k2d': '3 счёта', 'mk.k3d': '+9 новых',
  'mk.r1': 'Счёт #0142 · ООО «Вектор»', 'mk.r2': 'Счёт #0141 · Елена Коваль', 'mk.r3': 'Счёт #0139 · ФЛП Мельник', 'mk.r1d': 'сегодня', 'mk.r2d': 'до 22.12', 'mk.r3d': 'просрочен 4 дня',
  'mk.paid': 'Оплачен', 'mk.wait': 'Ждёт', 'mk.late': 'Долг', 'mk.part': 'Частично',
  'mk.f1': 'Оплата получена', 'mk.f1s': '#0142 · ₴12 400 · Monobank', 'mk.f2': 'ЕСВ через 3 дня', 'mk.f2s': 'Налоговый календарь', 'mk.f3': 'Новая онлайн-запись', 'mk.f3s': 'Елена · пт, 14:30',
  'mk.inv': 'Счёт', 'mk.inv.n': '№ 0142 от 18.12.2026', 'mk.inv.from': 'От', 'mk.inv.to': 'Кому', 'mk.inv.fromv': 'ФЛП Ткаченко А.', 'mk.inv.tov': 'ООО «Вектор»',
  'mk.inv.l1': 'Дизайн лендинга', 'mk.inv.l2': 'Адаптив под мобильные', 'mk.inv.l3': 'Сопровождение, декабрь', 'mk.inv.total': 'К оплате', 'mk.inv.pay': 'Оплатить через Monobank', 'mk.stamp': 'ОПЛАЧЕН',
  'mk.rem': 'Напоминание отправлено', 'mk.rem.s': 'ФЛП Мельник · #0139',
  'mk.cal': 'Календарь платежей', 'mk.cal.s': 'следующие 30 дней',
  'mk.c1': 'Оплата от ООО «Вектор»', 'mk.c1s': 'счёт #0141', 'mk.c2': 'ЕСВ за IV квартал', 'mk.c2s': 'налог', 'mk.c3': 'Зарплата команде', 'mk.c3s': '3 сотрудника', 'mk.c4': 'Аренда офиса', 'mk.c4s': 'регулярный платёж',
  'mk.soon': 'через 3 дня', 'mk.today': 'сегодня', 'mk.ok': 'запланировано', 'mk.lateC': 'просрочено',
  'mk.dec': 'дек', 'mk.jan': 'янв',
  'mk.book.n': 'Студия красоты «Линия»', 'mk.book.s': 'Маникюр + покрытие · 90 мин', 'mk.book.btn': 'Записаться на пт, 14:30',
  'mk.d1': 'Пн', 'mk.d2': 'Вт', 'mk.d3': 'Ср', 'mk.d4': 'Чт', 'mk.d5': 'Пт',
  'mk.k.todo': 'Запланировано', 'mk.k.doing': 'В работе', 'mk.k.done': 'Готово',
  'mk.it.1': 'Онбординг клиента', 'mk.it.2': 'API оплат', 'mk.it.3': 'Редизайн кабинета', 'mk.it.4': 'Фикс экспорта PDF', 'mk.it.5': 'Релиз 2.4',
  'mk.smm.todo': 'Черновик', 'mk.smm.doing': 'На согласовании', 'mk.smm.done': 'Опубликовано',
  'mk.smm.1': 'Reels: новинки декабря', 'mk.smm.2': 'Сторис: розыгрыш', 'mk.smm.3': 'Пост: кейс клиента', 'mk.smm.4': 'Карусель: 5 советов', 'mk.smm.5': 'Анонс акции',
  'mk.timer': 'Таймер · Редизайн кабинета', 'mk.timer.s': '2 ч 14 мин сегодня',
 },
 'en': {
  'mk.side.1': 'Dashboard', 'mk.side.2': 'Clients', 'mk.side.3': 'Invoices', 'mk.side.4': 'Cash book', 'mk.side.5': 'Payment calendar', 'mk.side.6': 'Tasks', 'mk.side.7': 'Inventory', 'mk.side.8': 'Team',
  'mk.biz': 'Linia Studio', 'mk.h': 'Overview', 'mk.month': 'December',
  'mk.k1': 'Revenue this month', 'mk.k2': 'Awaiting payment', 'mk.k3': 'Clients', 'mk.k1d': '+18% vs November', 'mk.k2d': '3 invoices', 'mk.k3d': '+9 new',
  'mk.r1': 'Invoice #0142 · Vector LLC', 'mk.r2': 'Invoice #0141 · Olena Koval', 'mk.r3': 'Invoice #0139 · Melnyk Co.', 'mk.r1d': 'today', 'mk.r2d': 'due 22 Dec', 'mk.r3d': '4 days overdue',
  'mk.paid': 'Paid', 'mk.wait': 'Pending', 'mk.late': 'Overdue', 'mk.part': 'Partial',
  'mk.f1': 'Payment received', 'mk.f1s': '#0142 · ₴12,400 · Monobank', 'mk.f2': 'Tax due in 3 days', 'mk.f2s': 'Tax calendar', 'mk.f3': 'New online booking', 'mk.f3s': 'Olena · Fri, 2:30 pm',
  'mk.inv': 'Invoice', 'mk.inv.n': 'No. 0142 · 18 Dec 2026', 'mk.inv.from': 'From', 'mk.inv.to': 'Bill to', 'mk.inv.fromv': 'O. Tkachenko', 'mk.inv.tov': 'Vector LLC',
  'mk.inv.l1': 'Landing page design', 'mk.inv.l2': 'Mobile layouts', 'mk.inv.l3': 'Support, December', 'mk.inv.total': 'Amount due', 'mk.inv.pay': 'Pay with Monobank', 'mk.stamp': 'PAID',
  'mk.rem': 'Reminder sent', 'mk.rem.s': 'Melnyk Co. · #0139',
  'mk.cal': 'Payment calendar', 'mk.cal.s': 'next 30 days',
  'mk.c1': 'Payment from Vector LLC', 'mk.c1s': 'invoice #0141', 'mk.c2': 'Social tax, Q4', 'mk.c2s': 'tax', 'mk.c3': 'Team payroll', 'mk.c3s': '3 employees', 'mk.c4': 'Office rent', 'mk.c4s': 'recurring',
  'mk.soon': 'in 3 days', 'mk.today': 'today', 'mk.ok': 'scheduled', 'mk.lateC': 'overdue',
  'mk.dec': 'dec', 'mk.jan': 'jan',
  'mk.book.n': 'Linia Beauty Studio', 'mk.book.s': 'Manicure + gel · 90 min', 'mk.book.btn': 'Book Fri, 2:30 pm',
  'mk.d1': 'Mon', 'mk.d2': 'Tue', 'mk.d3': 'Wed', 'mk.d4': 'Thu', 'mk.d5': 'Fri',
  'mk.k.todo': 'Planned', 'mk.k.doing': 'In progress', 'mk.k.done': 'Done',
  'mk.it.1': 'Client onboarding', 'mk.it.2': 'Payments API', 'mk.it.3': 'Dashboard redesign', 'mk.it.4': 'Fix PDF export', 'mk.it.5': 'Release 2.4',
  'mk.smm.todo': 'Draft', 'mk.smm.doing': 'In review', 'mk.smm.done': 'Published',
  'mk.smm.1': 'Reels: December drops', 'mk.smm.2': 'Stories: giveaway', 'mk.smm.3': 'Post: client case', 'mk.smm.4': 'Carousel: 5 tips', 'mk.smm.5': 'Sale announcement',
  'mk.timer': 'Timer · Dashboard redesign', 'mk.timer.s': '2 h 14 min today',
 },
}


class Page:
    """One output page: its merged dictionary plus helpers that print the
    Ukrainian text with a data-i18n key (the runtime swaps languages)."""

    def __init__(self, own, depth):
        self.T = {l: {**SHARED[l], **MOCK[l], **own.get(l, {})} for l in LANGS}
        for l in LANGS:
            for nid, name in NICHE_NAMES[l].items():
                self.T[l]['nn.' + nid] = name
        self.depth = depth
        self.used = set()
        self.solo = False  # page without its own #features/#pricing/#faq

    def has(self, key):
        return key in self.T['uk']

    def t(self, key, tag='span', cls='', attrs=''):
        if key not in self.T['uk']:
            raise KeyError(key)
        self.used.add(key)
        c = f' class="{cls}"' if cls else ''
        a = f' {attrs}' if attrs else ''
        return f'<{tag}{c} data-i18n="{key}"{a}>{self.T["uk"][key]}</{tag}>'

    def raw(self, key):
        self.used.add(key)
        return self.T['uk'][key]

    def url(self, path):
        if getattr(self, 'abs', False):  # 404 page: served at any depth
            return '/' + path
        return '../' * self.depth + path

    def script(self):
        keys = self.used | {'page.title', 'page.desc', 'dl.meta', 'pricing.day_note', 'pricing.year_note', 'pricing.free_note',
                            'season.newyear', 'season.halloween', 'season.easter', 'season.off',
                            'season.ny.count', 'season.ny.came', 'season.days', 'season.ea.count', 'season.ea.reply'}
        data = {l: {k: v for k, v in self.T[l].items() if k in keys} for l in LANGS}
        return '<script>window.T=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '</script>'


# ── Shared blocks ─────────────────────────────────────────────────────────

# Runs before paint so a dark page never flashes white.
# Theme: the visitor's own choice, otherwise by the clock (light 07:00–18:59).
# Season: New Year (19 Dec – 10 Jan), Halloween (24 Oct – 1 Nov), Easter
# (Orthodox, a week before to the day after). ?season=newyear|halloween|easter|none
# previews one; the visitor can switch the decorations off for that season.
THEME_JS = ("<script>(function(){var d=document.documentElement,n=new Date(),t,s,off;"
            "try{t=localStorage.getItem('fm-theme')}catch(e){}"
            "if(t!=='light'&&t!=='dark'){var h=n.getHours();t=h>=7&&h<19?'light':'dark'}d.dataset.theme=t;"
            "function ea(y){var a=y%4,b=y%7,c=y%19,e=(19*c+15)%30,f=(2*a+4*b-e+34)%7,m=Math.floor((e+f+114)/31),x=(e+f+114)%31+1;return new Date(y,m-1,x+13)}"
            "var m=n.getMonth()+1,x=n.getDate(),q=new URLSearchParams(location.search).get('season'),df=(n-ea(n.getFullYear()))/864e5;"
            "s=q||((m==12&&x>=19)||(m==1&&x<=10)?'newyear':(m==10&&x>=24)||(m==11&&x==1)?'halloween':df>=-7&&df<2?'easter':'');"
            "try{off=localStorage.getItem('fm-season-off')}catch(e){}"
            "if(s&&s!=='none'&&(q||off!==s+(n.getFullYear()-(m==1?1:0))))d.dataset.season=s"
            "})()</script>")


def head(p, path):
    title = html.escape(p.raw('page.title'))
    desc = html.escape(p.raw('page.desc'))
    url = SITE_URL + path
    return f'''<!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#FBFAF7">
{THEME_JS}
<link rel="icon" href="{p.url('assets/favicon.ico')}" sizes="32x32">
<link rel="icon" type="image/png" href="{p.url('assets/favicon-48.png')}" sizes="48x48">
<link rel="apple-touch-icon" href="{p.url('assets/apple-touch-icon.png')}">
<meta property="og:image" content="{SITE_URL}assets/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:image" content="{SITE_URL}assets/og.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Unbounded:wght@500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{p.url('assets/site.css')}">
</head>
<body>
'''


def nav(p, home):
    a = '' if home else p.url('')
    far = a if p.solo else ''
    links = [(far + '#features', 'nav.features'), ('#niches' if home else a + '#niches', 'nav.niches'),
             (far + '#pricing', 'nav.pricing'), (far + '#faq', 'nav.faq')]
    items = ''.join(f'<a href="{h}">{p.t(k)}</a>' for h, k in links)
    return f'''<header class="nav">
  <div class="wrap nav-in">
    <a class="brand" href="{p.url('') or './'}" aria-label="Fimaro"><img class="brand-mark" src="{p.url('assets/logo-mark.png')}" alt="" width="34" height="34">Fimaro</a>
    <nav class="nav-links">{items}</nav>
    <div class="nav-right">
      <button class="theme-t" type="button" data-theme-toggle aria-label="Light / dark"><svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg><svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg></button>
      <div class="lang" role="group" aria-label="Language"><button data-lang="uk" class="on">UA</button><button data-lang="ru">RU</button><button data-lang="en">EN</button></div>
      <a class="btn btn-primary btn-sm" href="{RELEASES}" data-dl>{p.t('nav.download')}</a>
      <button class="burger" aria-label="Menu" aria-expanded="false"><span></span><span></span><span></span></button>
    </div>
  </div>
  <div class="mnav">{items}<a class="btn btn-primary" href="{RELEASES}" data-dl>{ic('windows')}{p.t('btn.download')}</a></div>
</header>
'''


def checks(p, keys):
    return '<div class="checks">' + ''.join(f'<span>{ic("check")}{p.t(k)}</span>' for k in keys) + '</div>'


def dl_buttons(p, second=('#pricing', 'btn.pricing')):
    href = (p.url('') if p.solo and second[0].startswith('#') else '') + second[0]
    return f'''<div class="hero-cta">
        <a class="btn btn-primary" href="{RELEASES}" data-dl>{ic('windows')}{p.t('btn.download')}</a>
        <a class="btn btn-ghost" href="{href}">{p.t(second[1])}</a>
      </div>
      <div class="dl-meta"></div>
      <div class="dl-ss">{p.t('dl.ss')} <a href="{p.url('download/')}#why">{p.t('dl.ss.why')}</a></div>'''


def li_checks(p, keys, cls='bul'):
    if cls == 'bul':
        return '<ul class="bul">' + ''.join(f'<li><span class="tick">{ic("check")}</span>{p.t(k)}</li>' for k in keys) + '</ul>'
    return '<ul>' + ''.join(f'<li>{ic("check")}{p.t(k)}</li>' for k in keys) + '</ul>'


def plan_card(p, pid, name, keys, btn_key, href, cls=''):
    pr = PLANS[pid]
    note = f'{pr["m"]}/{pr.get("y_total", 0)}/{pr.get("saved", 0)}'
    badge = f'<div class="plan-badge">{p.t("pricing.popular")}</div>' if 'hot' in cls else ''
    btn_cls = 'btn btn-block ' + ('btn-primary' if 'hot' in cls else 'btn-ghost')
    dl = ' data-dl' if href == RELEASES else ''
    return f'''<div class="plan {cls} rv">
        {badge}
        <div class="plan-name">{name}</div>
        <div class="plan-price"><b data-price="{pr['m']}/{pr['y']}">₴{pr['m']}</b><span>{p.t('pricing.per')}</span></div>
        <div class="plan-note" data-note="{note}"></div>
        {p.t('pricing.' + {'free': 'free', 'pro': 'pro', 'business': 'biz'}[pid] + '.desc', 'p', 'plan-desc')}
        <ul>{''.join(f'<li>{ic("check")}{p.t(k)}</li>' for k in keys)}</ul>
        <a class="{btn_cls}" href="{href}"{dl}>{p.t(btn_key)}</a>
      </div>'''


def pricing(p):
    def money(n):
        return '₴' + f'{n:,}'.replace(',', ' ')
    more = ''.join(f'''<div class="mp rv"><div><b>{name}</b>{p.t(key, 'p')}</div>
        <div class="p"><strong data-price="{PLANS[pid]['m']}/{PLANS[pid]['y']}">{money(PLANS[pid]['m'])}</strong>{p.t('pricing.per')}</div></div>'''
                   for pid, name, key in (('holding', 'HOLDING', 'pricing.hold.desc'), ('enterprise', 'ENTERPRISE', 'pricing.ent.desc')))
    return f'''<section class="sec sec-soft" id="pricing">
  <div class="wrap">
    <div class="head rv">
      {p.t('pricing.tag', 'span', 'eyebrow')}
      {p.t('pricing.title', 'h2')}
      {p.t('pricing.sub', 'p', 'lead')}
      <div class="bill" role="group"><button data-period="m" class="on">{p.t('pricing.month')}</button><button data-period="y">{p.t('pricing.year')} <span class="save">−20%</span></button></div>
    </div>
    <div class="plans">
      {plan_card(p, 'free', 'FREE', ['pricing.free.1', 'pricing.free.2', 'pricing.free.3', 'pricing.free.4'], 'pricing.btn.free', RELEASES)}
      {plan_card(p, 'pro', 'PRO', ['pricing.pro.1', 'pricing.pro.2', 'pricing.pro.3', 'pricing.pro.4', 'pricing.pro.5', 'pricing.pro.6'], 'pricing.btn.pro', RELEASES, 'hot')}
      {plan_card(p, 'business', 'BUSINESS', ['pricing.biz.1', 'pricing.biz.2', 'pricing.biz.3', 'pricing.biz.4', 'pricing.biz.5'], 'pricing.btn.biz', RELEASES)}
    </div>
    <div class="more-plans">{more}</div>
    <div class="value rv"><big>{p.t('value.big')}<small>{p.raw('value.small')}</small></big>{p.t('value.text', 'p')}<a class="btn btn-accent" href="{RELEASES}" data-dl>{p.t('btn.start')}</a></div>
    <div class="guarantees">{''.join(f'<span>{ic("check")}{p.t(k)}</span>' for k in ('guar.1', 'guar.2', 'guar.3'))}</div>
    <div class="paymethods">{''.join(p.t(k) for k in ('pay.card', 'pay.mono', 'pay.crypto', 'pay.invoice'))}</div>
    <p class="muted" style="text-align:center;margin-top:14px;font-size:14px">{p.t('pricing.how')}</p>
  </div>
</section>
'''


def faq(p, pairs):
    items = ''.join(f'<details class="rv"><summary>{p.t(q)}<i></i></summary>{p.t(a, "p")}</details>' for q, a in pairs)
    return f'''<section class="sec" id="faq">
  <div class="wrap">
    <div class="head rv">{p.t('faq.tag', 'span', 'eyebrow')}{p.t('faq.title', 'h2')}</div>
    <div class="faq">{items}</div>
  </div>
</section>
'''


def cta(p, title_key):
    return f'''<section class="sec-tight">
  <div class="wrap">
    <div class="cta rv">
      {p.t(title_key, 'h2')}
      {p.t('cta.sub', 'p', 'lead')}
      {dl_buttons(p)}
    </div>
  </div>
</section>
'''


NICHE_PAGES = [  # folder, niche-name key, icon, color
    ('salon', 'niche.salon', 'sparkle', '#EC4899'),
    ('fop', 'niche.fop', 'calc', '#10B981'),
    ('freelance', 'niche.freelance', 'laptop', '#3B82F6'),
    ('it', 'niche.it', 'monitor', '#0EA5E9'),
    ('smm', 'niche.smm', 'megaphone', '#8B5CF6'),
]


def footer(p):
    home = p.url('') or './'
    far = home if p.solo else ''
    soc = [('https://t.me/fimaroapp_official', 'telegram', 'Telegram'), ('https://www.instagram.com/fimaro.app/', 'instagram', 'Instagram'),
           ('https://x.com/fimaroapp', 'xlogo', 'X'), ('https://www.threads.com/@fimaro.app', 'threads', 'Threads'),
           ('https://www.tiktok.com/@fimaro.app', 'tiktok', 'TikTok'), ('https://github.com/Fimaro-App', 'github', 'GitHub')]
    socials = ''.join(f'<a href="{u}" target="_blank" rel="noopener" aria-label="{n}">{ic(i)}</a>' for u, i, n in soc)
    return f'''<footer class="foot">
  <div class="wrap">
    <div class="foot-grid">
      <div><a class="brand" href="{home}"><img class="brand-mark" src="{p.url('assets/logo-mark.png')}" alt="" width="34" height="34">Fimaro</a>{p.t('foot.about', 'p')}<div class="socials">{socials}</div></div>
      {PM.footer_cols(sys.modules[__name__], p)}
    </div>
    <div class="foot-bottom">{p.t('foot.copy')}<nav class="foot-legal"><a href="{p.url('agreement/')}">{p.t('lg.agreement')}</a><a href="{p.url('terms/')}">{p.t('lg.terms')}</a><a href="{p.url('privacy/')}">{p.t('lg.privacy')}</a></nav>{p.t('foot.made')}</div>
  </div>
</footer>
'''


def tail(p):
    extra = PM.tail_extra(sys.modules[__name__], p)
    return f'''{extra}{p.script()}
<script src="{p.url('assets/site.js')}" defer></script>
</body>
</html>
'''


# ── Product mockups ───────────────────────────────────────────────────────
def app_window(p):
    side = ''.join(p.t(f'mk.side.{i}', 'span', 'on' if i == 1 else '') for i in range(1, 9))
    chart = ('<svg viewBox="0 0 300 96" preserveAspectRatio="none"><defs><linearGradient id="ga" x1="0" y1="0" x2="0" y2="1">'
             '<stop offset="0" stop-color="#8B6CFF" stop-opacity=".55"/><stop offset="1" stop-color="#8B6CFF" stop-opacity="0"/></linearGradient></defs>'
             '<path d="M0 78 C30 70 45 74 70 60 S120 52 140 44 S190 50 210 34 S260 20 300 12 L300 96 L0 96 Z" fill="url(#ga)"/>'
             '<path d="M0 78 C30 70 45 74 70 60 S120 52 140 44 S190 50 210 34 S260 20 300 12" fill="none" stroke="#A48CFF" stroke-width="2.5"/>'
             '<circle cx="300" cy="12" r="4" fill="#fff"/></svg>')
    rows = [('mk.r1', 'mk.r1d', '₴12 400', 'ok', 'mk.paid'), ('mk.r2', 'mk.r2d', '₴8 900', 'part', 'mk.part'), ('mk.r3', 'mk.r3d', '₴15 000', 'late', 'mk.late')]
    rows_html = ''.join(f'<div class="row"><div>{p.t(a)}{p.t(b, "small")}</div><div>{s}</div>{p.t(k, "span", "pill " + c)}</div>' for a, b, s, c, k in rows)
    return f'''<div class="app" aria-hidden="true">
        <div class="app-bar"><i></i><i></i><i></i><b>Fimaro</b></div>
        <div class="app-body">
          <div class="app-side"><div class="app-biz"><em>Л</em>{p.t('mk.biz')}</div><div class="app-nav">{side}</div></div>
          <div class="app-main">
            <div class="app-h">{p.t('mk.h')}{p.t('mk.month', 'small')}</div>
            <div class="kpis">
              <div class="kpi">{p.t('mk.k1', 'small')}<b>₴184 300</b>{p.t('mk.k1d', 'span', 'up')}</div>
              <div class="kpi">{p.t('mk.k2', 'small')}<b>₴23 900</b>{p.t('mk.k2d', 'span', 'warn')}</div>
              <div class="kpi">{p.t('mk.k3', 'small')}<b>142</b>{p.t('mk.k3d', 'span', 'up')}</div>
            </div>
            <div class="chart">{chart}</div>
            <div class="rows">{rows_html}</div>
          </div>
        </div>
      </div>'''


def float_card(p, cls, icon, color, title, sub):
    return f'<div class="float {cls}" aria-hidden="true"><span class="ic {color}">{ic(icon)}</span><div>{p.t(title, "b")}{p.t(sub, "small")}</div></div>'


def invoice_doc(p):
    lines = [('mk.inv.l1', '1', '₴7 000'), ('mk.inv.l2', '1', '₴3 400'), ('mk.inv.l3', '1', '₴2 000')]
    lh = ''.join(f'<div class="doc-line">{p.t(a)}<span>{q}</span><span>{s}</span></div>' for a, q, s in lines)
    return f'''<div class="doc" aria-hidden="true">
          <div class="doc-top"><div class="doc-logo">Т</div><h4>{p.t('mk.inv')}{p.t('mk.inv.n', 'small')}</h4></div>
          <div class="doc-meta"><div>{p.t('mk.inv.from', 'small')}{p.t('mk.inv.fromv', 'b')}</div><div>{p.t('mk.inv.to', 'small')}{p.t('mk.inv.tov', 'b')}</div></div>
          {lh}
          <div class="doc-total">{p.t('mk.inv.total')}<b>₴12 400</b></div>
          <div class="paybtn">{ic('card')}{p.t('mk.inv.pay')}</div>
          {p.t('mk.stamp', 'div', 'stamp')}
        </div>'''


def pay_calendar(p):
    rows = [('18', 'mk.dec', 'mk.c1', 'mk.c1s', '+₴8 900', 'in', 'mk.today', 'ok'),
            ('20', 'mk.dec', 'mk.c2', 'mk.c2s', '−₴1 902', 'out', 'mk.soon', 'soon'),
            ('25', 'mk.dec', 'mk.c3', 'mk.c3s', '−₴64 500', 'out', 'mk.ok', 'ok'),
            ('01', 'mk.jan', 'mk.c4', 'mk.c4s', '−₴18 000', 'out', 'mk.ok', 'ok')]
    rh = ''.join(f'''<div class="cal-row"><div class="cal-d">{d}{p.t(m, 'small')}</div><div>{p.t(t, 'b')}{p.t(s, 'em')}</div>
            <div style="text-align:right"><div class="amt {c}">{a}</div>{p.t(st, 'span', 'chip-s ' + sc)}</div></div>''' for d, m, t, s, a, c, st, sc in rows)
    return f'<div class="cal" aria-hidden="true"><div class="cal-h">{p.t("mk.cal")}{p.t("mk.cal.s", "small")}</div>{rh}</div>'


def booking(p):
    days = [('mk.d1', '15', 'off'), ('mk.d2', '16', ''), ('mk.d3', '17', ''), ('mk.d4', '18', ''), ('mk.d5', '19', 'on')]
    dh = ''.join(f'<div class="day {c}">{p.t(k, "small")}{n}</div>' for k, n, c in days)
    slots = [('10:00', ''), ('11:30', 'busy'), ('13:00', ''), ('14:30', 'pick'), ('16:00', ''), ('17:30', 'busy'), ('18:00', ''), ('19:30', '')]
    sh = ''.join(f'<div class="slot {c}">{s}</div>' for s, c in slots)
    return f'''<div class="book" aria-hidden="true">
          <div class="book-h"><div class="ava">Л</div><div>{p.t('mk.book.n', 'b')}{p.t('mk.book.s', 'small')}</div></div>
          <div class="days">{dh}</div><div class="slots">{sh}</div>
          <div class="btn btn-accent btn-block">{p.t('mk.book.btn')}</div>
        </div>'''


def kanban(p, cols, cards):
    out = []
    for i, ck in enumerate(cols):
        items = ''.join(f'<div class="kcard" style="--c:{c}"><i></i>{p.t(k)}{p.t(s, "small") if s else ""}</div>' for col, k, s, c in cards if col == i)
        out.append(f'<div class="kcol"><small>{p.t(ck)}</small>{items}</div>')
    return '<div class="kan" aria-hidden="true">' + ''.join(out) + '</div>'


# ── Home ──────────────────────────────────────────────────────────────────
def build_home():
    p = Page(HOME, 0)
    o = [head(p, ''), nav(p, True)]
    o.append(f'''<main>
<section class="hero">
  <div class="wrap hero-grid">
    <div>
      <span class="eyebrow"><span class="dot"></span>{p.t('hero.eyebrow')}</span>
      {p.t('hero.title', 'h1')}
      {p.t('hero.sub', 'p', 'lead')}
      {dl_buttons(p)}
      {checks(p, ['check.free', 'check.nocard', 'check.ua'])}
    </div>
    <div class="hero-visual">
      {app_window(p)}
      {float_card(p, 'f1', 'check', 'mint', 'mk.f1', 'mk.f1s')}
      {float_card(p, 'f2', 'bell', 'amber', 'mk.f2', 'mk.f2s')}
      {float_card(p, 'f3', 'calendar', 'violet', 'mk.f3', 'mk.f3s')}
    </div>
  </div>
</section>
''')
    chips = ''.join(f'<span class="chip" style="--c:{c}"><i></i>{p.t("nn." + nid)}</span>' for nid, c in NICHE_LIST)
    o.append(f'''<section class="marquee-wrap">
  <div class="wrap">{p.t('m.title', 'p', 'marquee-title')}</div>
  <div class="marquee"><div class="marquee-track">{chips}{chips.replace('data-i18n=', 'aria-hidden="true" data-i18n=')}</div></div>
</section>

<section class="sec-tight">
  <div class="wrap stats">
    <div class="stat rv"><b>37</b>{p.t('st.1')}</div>
    <div class="stat rv"><b>27</b>{p.t('st.2')}</div>
    <div class="stat rv">{p.t('st.3n', 'b')}{p.t('st.3')}</div>
    <div class="stat rv"><b class="grad">₴0</b>{p.t('st.4')}</div>
  </div>
</section>
''')
    tools = ''.join(p.t(f'swap.t{i}', 'span', 'tool') for i in range(1, 9))
    o.append(f'''<section class="sec sec-dark">
  <div class="wrap">
    <div class="head rv">{p.t('swap.tag', 'span', 'eyebrow')}{p.t('swap.title', 'h2')}{p.t('swap.sub', 'p', 'lead')}</div>
    <div class="swap">
      <div class="tools rv">{tools}</div>
      <div class="swap-arrow rv">{ic('arrow')}</div>
      <div class="one rv"><span class="brand"><img class="brand-mark" src="{p.url('assets/logo-mark.png')}" alt="" width="34" height="34">Fimaro</span>{li_checks(p, [f'swap.f{i}' for i in range(1, 6)], 'plain')}</div>
    </div>
  </div>
</section>

<section class="sec" id="features">
  <div class="wrap">
    <div class="feat">
      <div class="feat-text rv">{p.t('f1.tag', 'span', 'eyebrow')}{p.t('f1.title', 'h2')}{p.t('f1.sub', 'p', 'lead')}{li_checks(p, ['f1.b1', 'f1.b2', 'f1.b3', 'f1.b4'])}</div>
      <div class="stage rv">{invoice_doc(p)}
        <div class="mini" style="left:18px;bottom:18px"><span class="ic amber" style="background:var(--amber-soft);color:#B45309">{ic('bell')}</span><div>{p.t('mk.rem')}{p.t('mk.rem.s', 'small')}</div></div>
      </div>
    </div>

    <div class="feat flip">
      <div class="feat-text rv">{p.t('f2.tag', 'span', 'eyebrow')}{p.t('f2.title', 'h2')}{p.t('f2.sub', 'p', 'lead')}{li_checks(p, ['f2.b1', 'f2.b2', 'f2.b3', 'f2.b4'])}</div>
      <div class="stage mint rv">{pay_calendar(p)}</div>
    </div>

    <div class="feat">
      <div class="feat-text rv">{p.t('f3.tag', 'span', 'eyebrow')}{p.t('f3.title', 'h2')}{p.t('f3.sub', 'p', 'lead')}{li_checks(p, ['f3.b1', 'f3.b2', 'f3.b3', 'f3.b4'])}</div>
      <div class="stage amber rv">{booking(p)}</div>
    </div>
  </div>
</section>
''')
    # 12-column grid: 8+4 / 4+4+4 / 8+4
    order = [('kanban', 'b.1', 'w8'), ('box', 'b.2', ''), ('users', 'b.3', ''), ('file', 'b.4', ''), ('truck', 'b.5', ''), ('chart', 'b.6', 'w12')]
    bento = ''.join(f'<div class="cell {c} rv"><div class="ico">{ic(i)}</div>{p.t(k + ".t", "h3")}{p.t(k + ".d", "p")}</div>' for i, k, c in order)
    o.append(f'''<section class="sec sec-soft">
  <div class="wrap">
    <div class="head rv">{p.t('b.tag', 'span', 'eyebrow')}{p.t('b.title', 'h2')}</div>
    <div class="bento">{bento}</div>
  </div>
</section>
''')
    xniches = list(NICHE_PAGES) + [(n['path'], n['name'], XM.NEW_ICONS.get(n['path'], 'sparkle'), n['color']) for n in PM.NEW_NICHES]
    o.append(f'''<section class="sec" id="niches">
  <div class="wrap">
    <div class="head rv">{p.t('n.tag', 'span', 'eyebrow')}{p.t('n.title', 'h2')}{p.t('n.sub', 'p', 'lead')}</div>
    {XM.explorer_block(sys.modules[__name__], p, xniches)}
  </div>
</section>
<section class="sec">
  <div class="wrap">
    <div class="head rv">{p.t('h.tag', 'span', 'eyebrow')}{p.t('h.title', 'h2')}</div>
    <div class="steps">{''.join(f'<div class="step rv">{p.t(f"h.{n}.t", "h3")}{p.t(f"h.{n}.d", "p")}</div>' for n in (1, 2, 3))}</div>
    <div class="steps-cta rv">{dl_buttons(p)}</div>
  </div>
</section>
''')
    B = sys.modules[__name__]
    o.append(PM.savings_block(B, p))
    o.append(pricing(p))
    o.append(PM.reviews_block(B, p))
    o.append(faq(p, [('q.1', 'a.1'), ('q.2', 'a.2'), ('faq.data.q', 'faq.data.a'), ('q.3', 'a.3'), ('q.4', 'a.4'),
                     ('faq.pay.q', 'faq.pay.a'), ('faq.cancel.q', 'faq.cancel.a'), ('q.5', 'a.5')]))
    o.append(cta(p, 'cta.title'))
    o.append('</main>\n')
    o.append(footer(p))
    o.append(tail(p))
    return ''.join(o)


# ── Niche pages ───────────────────────────────────────────────────────────
FEAT_ICONS = {'booking': 'calendar', 'clients': 'users', 'cash': 'wallet', 'services': 'list', 'wh': 'box', 'tax': 'calendar',
              'prro': 'receipt', 'hr': 'idcard', 'inv': 'file', 'proj': 'kanban', 'timer': 'timer', 'pass': 'lock',
              'team': 'users', 'plan': 'calendar', 'tasks': 'tasks', 'folio': 'image'}


def niche_visual(p, folder):
    if folder == 'salon':
        return f'<div class="stage">{booking(p)}</div>' + float_card(p, 'f3', 'check', 'mint', 'mk.f3', 'mk.f3s')
    if folder == 'fop':
        return f'<div class="stage mint">{pay_calendar(p)}</div>' + float_card(p, 'f1', 'bell', 'amber', 'mk.f2', 'mk.f2s')
    if folder == 'freelance':
        return f'<div class="stage">{invoice_doc(p)}</div>' + float_card(p, 'f1', 'check', 'mint', 'mk.f1', 'mk.f1s')
    if folder == 'it':
        cards = [(0, 'mk.it.1', '', '#38BDF8'), (0, 'mk.it.5', '', '#F59E0B'), (1, 'mk.it.3', 'mk.timer.s', '#8B6CFF'), (1, 'mk.it.2', '', '#10B981'), (2, 'mk.it.4', '', '#EC4899')]
        return (f'<div class="stage">{kanban(p, ["mk.k.todo", "mk.k.doing", "mk.k.done"], cards)}</div>'
                + float_card(p, 'f1', 'timer', 'violet', 'mk.timer', 'mk.timer.s'))
    cards = [(0, 'mk.smm.4', '', '#F472B6'), (0, 'mk.smm.5', '', '#F59E0B'), (1, 'mk.smm.1', '', '#8B6CFF'), (1, 'mk.smm.2', '', '#38BDF8'), (2, 'mk.smm.3', '', '#10B981')]
    return (f'<div class="stage">{kanban(p, ["mk.smm.todo", "mk.smm.doing", "mk.smm.done"], cards)}</div>'
            + float_card(p, 'f1', 'check', 'mint', 'mk.f1', 'mk.f1s'))


def build_niche(folder, name_key, icon, color):
    data = json.load(io.open(os.path.join(ROOT, '_build', 'niches', folder + '.json'), encoding='utf8'))
    for l in LANGS:  # page title/description from the niche's own hero
        d = data[l]
        d['page.title'] = f"Fimaro — {SHARED[l][name_key]}: {d['hero.title1']} {d['hero.title2']}"
        d['page.desc'] = d['hero.sub']
        d['hero.title'] = f"{d['hero.title1']}<br><span class=\"grad\">{d['hero.title2']}</span>"
    p = Page(data, 1)
    uk = p.T['uk']
    o = [head(p, folder + '/'), nav(p, False)]
    trust = [k for k in ('hero.trust1', 'hero.trust2', 'hero.trust3') if k in uk]
    o.append(f'''<main>
<section class="hero niche-hero" style="--c:{color}">
  <div class="wrap hero-grid">
    <div>
      <a class="crumb" href="../">{ic('back')}{p.t('nav.back')}</a><br>
      <span class="eyebrow"><span class="dot"></span>{p.t('hero.badge')}</span>
      {p.t('hero.title', 'h1')}
      {p.t('hero.sub', 'p', 'lead')}
      {dl_buttons(p)}
      {checks(p, trust)}
    </div>
    <div class="hero-visual">{niche_visual(p, folder)}</div>
  </div>
</section>
''')
    feats = []
    for k in uk:
        if k.startswith('feat.') and k.endswith('.title'):
            feats.append(k.split('.')[1])
    cells = []
    for i, f in enumerate(feats):
        tags = [k for k in (f'feat.{f}.t1', f'feat.{f}.t2', f'feat.{f}.t3') if k in uk]
        tag_html = ('<div class="tags">' + ''.join(p.t(k) for k in tags) + '</div>') if tags else ''
        dark = ' dark' if i == 0 else ''
        cells.append(f'<div class="cell{dark} rv"><div class="ico">{ic(FEAT_ICONS.get(f, "check"))}</div>{p.t(f"feat.{f}.title", "h3")}{p.t(f"feat.{f}.desc", "p")}{tag_html}</div>')
    o.append(f'''<section class="sec" id="features">
  <div class="wrap">
    <div class="head rv">{p.t('features.tag', 'span', 'eyebrow')}{p.t('features.title', 'h2')}{p.t('features.sub', 'p', 'lead')}</div>
    <div class="feat-grid">{''.join(cells)}</div>
  </div>
</section>
''')
    if 'sc.sec.title' in uk:
        items = ''.join(f'<div class="shield rv"><div class="ico">{ic(i)}</div>{p.t(f"sc.sec.l{n}", "b")}</div>'
                        for n, i in ((1, 'shield'), (2, 'key'), (3, 'monitor'), (4, 'lock')) if f'sc.sec.l{n}' in uk)
        o.append(f'''<section class="sec sec-dark">
  <div class="wrap sec-grid">
    <div class="rv">{p.t('sc.sec.title', 'h2')}<div style="height:18px"></div>{p.t('sc.sec.desc', 'p', 'lead')}</div>
    <div class="shield-list">{items}</div>
  </div>
</section>
''')
    if 'sc.cal.title' in uk:
        o.append(f'''<section class="sec sec-soft">
  <div class="wrap feat">
    <div class="feat-text rv">{p.t('sc.cal.title', 'h2')}{p.t('sc.cal.desc', 'p', 'lead')}</div>
    <div class="stage mint rv">{pay_calendar(p)}</div>
  </div>
</section>
''')
    o.append(f'''<section class="sec">
  <div class="wrap">
    <div class="head rv">{p.t('how.title', 'h2')}</div>
    <div class="steps">{''.join(f'<div class="step rv">{p.t(f"how.s{n}.title", "h3")}{p.t(f"how.s{n}.desc", "p")}</div>' for n in (1, 2, 3))}</div>
    <div class="steps-cta rv">{dl_buttons(p)}</div>
  </div>
</section>
''')
    o.append(pricing(p))
    pairs = [(f'faq.q{n}', f'faq.a{n}') for n in range(1, 5) if f'faq.q{n}' in uk]
    pairs += [('faq.data.q', 'faq.data.a'), ('faq.pay.q', 'faq.pay.a'), ('faq.cancel.q', 'faq.cancel.a')]
    o.append(faq(p, pairs))
    o.append(PM.others_row(sys.modules[__name__], p, 'niche', folder))
    o.append(cta(p, 'cta.title'))
    o.append('</main>\n')
    o.append(footer(p))
    o.append(tail(p))
    return ''.join(o)


def build_legal(doc):
    from legal import DOCS, EDITION
    slug, title, sections = doc
    key = {'agreement': 'lg.agreement', 'terms': 'lg.terms', 'privacy': 'lg.privacy.full'}[slug]
    own = {l: {'page.title': f"{SHARED[l][key]} — Fimaro", 'page.desc': f"{SHARED[l][key]} Fimaro.",
               'lg.note': SHARED[l]['lg.note'].format(d=EDITION)} for l in LANGS}
    p = Page(own, 1)
    p.solo = True
    names = {'agreement': 'lg.agreement', 'terms': 'lg.terms', 'privacy': 'lg.privacy.full'}
    docs = ''.join(f'<a class="ld{" on" if s == slug else ""}" href="../{s}/">{p.t(names[s])}</a>' for s, _, _ in DOCS)
    toc = ''.join(f'<a href="#{sid}" data-sec="{sid}"{" class=\"on\"" if i == 0 else ""}>{st}</a>' for i, (sid, st, _) in enumerate(sections))
    body = ''.join(f'<section class="lsec{" on" if i == 0 else ""}" id="{sid}"><h2>{st}</h2>{html_}</section>' for i, (sid, st, html_) in enumerate(sections))
    o = [head(p, slug + '/'), nav(p, False)]
    o.append(f'''<main class="legal-page">
<div class="wrap">
  <a class="crumb" href="../">{ic('back')}{p.t('lg.back')}</a>
  <h1 class="legal-h">{p.t(key, 'span')}</h1>
  {p.t('lg.note', 'p', 'legal-note')}
  <div class="legal">
    <aside class="legal-side">
      <nav class="legal-docs" aria-label="{p.raw('lg.docs')}">{docs}</nav>
      <nav class="legal-toc">{toc}</nav>
    </aside>
    <article class="legal-body" lang="uk">{body}</article>
  </div>
</div>
</main>
''')
    o.append(footer(p))
    o.append(tail(p))
    return ''.join(o)


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, 'w', encoding='utf8', newline='\n') as f:
        f.write(text)
    print('wrote', rel, len(text))


import pages_more as PM  # noqa: E402 — needs the helpers above
PM.setup(sys.modules[__name__])
import explorer as XM  # noqa: E402
XM.setup(sys.modules[__name__])


def main():
    write('index.html', build_home())
    for folder, key, icon, color in NICHE_PAGES:
        write(f'{folder}/index.html', build_niche(folder, key, icon, color))
    from legal import DOCS
    for d in DOCS:
        write(f'{d[0]}/index.html', build_legal(d))
    urls = [''] + [f + '/' for f, _, _, _ in NICHE_PAGES] + [d[0] + '/' for d in DOCS]
    urls += PM.build_all(sys.modules[__name__])
    write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + ''.join(f'  <url><loc>{SITE_URL}{u}</loc></url>\n' for u in urls) + '</urlset>\n')
    write('robots.txt', f'User-agent: *\nAllow: /\nSitemap: {SITE_URL}sitemap.xml\n')


if __name__ == '__main__':
    main()
