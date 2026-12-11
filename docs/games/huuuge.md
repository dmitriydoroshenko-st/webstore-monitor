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
- **09→10.12:** на главной появилась карточка 450% без баннера (1.056T фишек, ₴108.90). Остальное без изменений. → `reports/2026-12-10.md`
- **10.12 (US):** первый снимок через VPN; цены ≈ ₴/54 (пакеты $0.99–19.99, Boost Offer $74.99). На главной вместо Trendy Offer и карточки 450% — два новых оффера с баннерами от 10.12 (Charms Magical Bundle, CHASE Charm Magical Offer, по $1.99). Утренний UA их не показывал — сменилось ли по времени или отличается по стране, проверить следующим UA-снимком → `reports/2026-12-10.md`.
- **10→11.12 (UA, US):** ушли Guaranteed Boost, Trendy Offer, карточка 450%, Charms Magical и CHASE; новые на главной — Loyal Partner ($1.99), Candy Chase ×2 ($1.99, $0.99), Ruby Craze ($3.99), Fast Track ($9.99); новый раздел **Pick One Offer!** (3 набора по $1.99, «Buy all» за $1.99); Offer Trail: +4 бесплатных шага вокруг 3 платных. Вчерашняя разница UA/US — по времени, не по стране. → `reports/2026-12-11.md`
