# Monopoly Bingo

Карточка: `registry/shops/monopoly-bingo.yaml`. Снимки: `snapshots/monopoly-bingo/UA/`.

## Вход и съёмка
- Входа через Facebook нет — только поле **User ID** (из меню игры). User ID прислал Dima Prymak 08.12.2026 (в `.env`).
- Вход сохраняется между днями (10.12 входить заново не пришлось; 09.12 сессия слетала).
- Каталог — в HTML страницы (Next.js), отдельного API нет (только `/api/loyalty/*`). Снимаем полный текст страницы.
- **Валюта по IP, не по локали:** при `/en-us/` в адресе цены в гривнах.
- Бот только смотрит: «Claim» и покупки не нажимать.

## Что в магазине (10.12.2026)
- Клуб лояльности The Capital Club (очки за покупки, 6 уровней наград в гемах), ежедневный бесплатный подарок.
- First Time Offers (4, в т.ч. Renovation Celebration), 4 Web Exclusive Offers (Capital Club), 9 пакетов Cash, 8 пакетов Gems.
- Страница Executive Club (`/en-us/categories/executive-club`) — VIP по приглашению, без покупок.

## История изменений
- **08→09.12:** раздел GIFTS → VAULT, в меню Rewards; **все цены снижены на 4–9%**, появились зачёркнутые цены; пакеты переименованы (Big Wig → Big Wig Bundle, Mogul → Vault of Cash…), объёмы и очки клуба изменены. Оговорка: 08.12 не записывали названия офферов, пометка club_only 09.12 не видна в тексте.
- **09→10.12:** новый First Time Offer **Renovation Celebration** (−50%, 1K Cash, ₴1 636.90); в меню вместо Vault/Rewards — **Executive Club**; пропали бейджи BEST VALUE / MOST POPULAR. Цены без изменений. Скидки «N% OFF», доп. предметы у Cash и ярлык WEB EXCLUSIVE — скорее всего, шум метода (раньше не записывали). → `reports/2026-12-10.md`
