# Huuuge Casino

Карточка: `registry/shops/huuuge.yaml`. Снимки: `snapshots/huuuge/UA/` и `US/` (US — через Surfshark).

## Вход и съёмка
- Вход через Facebook, **только под FB2 (Lilit) и только в Claude in Chrome**.
  - Во встроенном браузере окно входа ФБ не возвращает результат.
  - Под FB4 (Barry) сервер Huuuge `POST /api/auth/facebook` отвечал 403 (09.12).
- Платформа Appcharge (видно по utm `appcharge_...` в перенаправлениях).
- Названия офферов на главной — по именам картинок-баннеров (`2026_12_09_TrendyOffer_WEB_HEADER.png` и т.п.); текста с названием на карточке нет.
- Иконки наград — по именам файлов картинок: `CHARMS_BOX_REGULAR` — чармы, `CHARMS_BOX_MAGICAL` — магические чармы, `CHARMS_BOX_TIME_BASED_CHARMS(_PACK)` — Time-Based чармы, `CHARMS_TRADE_TOKEN` — жетоны обмена чармов (золотая H), `LOYALTY_POINTS` — очки H Rewards (красная H), `XP_BOOST` — x2 Boost, `BB_BOOST` — буст BB, `HEIST_RUBIES` — рубины, `HEIST_FAST_TRACK` — Fast Track, `MINIGAME_MOVE` — ходы мини-игры, `DIAMONDS` — алмазы, `BATTLE_PASS_POINTS` — очки пропуска.
- **Offer Trail** — цепочка отдельных карточек по одной награде (11.12: 19 шагов, 3 платных). В DOM у шага есть картинка `*_MAIN`; снимать каждую карточку отдельной позицией.
- Главная — обычный магазин; `/vip` — Golden Ring только для VIP.
- Без входа видны способы оплаты: Mastercard, Visa, Apple Pay, Google Pay, PayPal.

## Что в магазине (10.12.2026)
- Бонусы вебстора: +10% фишек, x1 награды.
- 6 офферов на главной (1st Time Offer, Guaranteed Boost, Trendy, карточка 450% без баннера, Prestige Deluxe/Pass Token, Boost).
- Daily Gift (24B, стрик), цепочка офферов 450% (3 шага по ₴108.90 + бесплатные награды), 5 Chip Bundles (₴53.90–1 092.90, +350%). Цены в гривнах.

## История изменений

Ведётся локально, вне git: `reports/history/huuuge.md`.
