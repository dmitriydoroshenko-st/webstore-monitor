# Huuuge Casino

Карточка: `registry/shops/huuuge.yaml`. Снимки: `snapshots/huuuge/UA/` и `US/` (US — через Surfshark).

## Вход и съёмка
- Вход через Facebook, **только под FB2 (Lilit) и только в Claude in Chrome**.
  - Во встроенном браузере окно входа ФБ не возвращает результат.
  - Под FB4 (Barry) сервер Huuuge `POST /api/auth/facebook` отвечал 403 (09.12).
- Платформа Appcharge (видно по utm `appcharge_...` в перенаправлениях).
- Названия офферов на главной — по именам картинок-баннеров (`2026_12_09_TrendyOffer_WEB_HEADER.png` и т.п.); текста с названием на карточке нет.
- Главная — обычный магазин; `/vip` — Golden Ring только для VIP.
- Без входа видны способы оплаты: Mastercard, Visa, Apple Pay, Google Pay, PayPal.

## Что в магазине (10.12.2026)
- Бонусы вебстора: +10% фишек, x1 награды.
- 6 офферов на главной (1st Time Offer, Guaranteed Boost, Trendy, карточка 450% без баннера, Prestige Deluxe/Pass Token, Boost).
- Daily Gift (24B, стрик), цепочка офферов 450% (3 шага по ₴108.90 + бесплатные награды), 5 Chip Bundles (₴53.90–1 092.90, +350%). Цены в гривнах.

## История изменений

Ведётся локально, вне git: `reports/history/huuuge.md`.
