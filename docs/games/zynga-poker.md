# Zynga Poker

Карточка: `registry/shops/zynga-poker.yaml`. Статус: **заблокировано**.

## Вход
- store.zynga.com — список игр Zynga, вход только по **QR-коду** («Scan the QR code with the device you use to play the game»), через Facebook входа нет.
- QR не логинит браузер на компьютере — он открывает веб-магазин на телефоне. Ссылка с телефона Dima: `store.zyngapoker.com/?utm_source=zstore&zt=<токен>` — это и есть шоп Zynga Poker.
- Аккаунт игры привязан к FB2 (Dima, 08.12).

## Блокировки
1. **Allowlist Claude.** store.zyngapoker.com запрошен у Mateusz Powałowski в #bt-general 09.12; он дважды ответил, что добавил, но 10.12 домен по-прежнему «blocked by your organization's policy» и во встроенном браузере, и в Claude in Chrome (store.zynga.com при этом открывается).
2. **Провайдер.** В обычном Chrome домен перенаправляется на `blocked.vegatele.com` (Vega; блокировка по решениям в рамках военного положения в Украине) — отсюда и ошибка сертификата. С украинского IP не откроется даже после allowlist → **обходится VPN Surfshark** (есть с 10.12.2026). Остаётся allowlist.

## Когда откроется
Открыть ссылку Dima (если токен истёк — попросить свежую) и снять каталог.
