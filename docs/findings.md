# Технические находки

Общее для всех шопов: Playliner, доступ Claude к сайтам, браузер, что выяснили при обходе шопов. По конкретной игре — `docs/games/<игра>.md`.

- Playliner API (нужна сессия Sensor Tower в браузере):
  - `POST /playliner/api/v1/news/get/1`, тело
    `{"filters":{"tags":[1056],"games":[],"genres":[],"sortBy":"date","newsGroupLast":true},"lang":"en","beforeId":<id последней статьи>}`
    → `data.news` (30 на страницу), `data.hasMore`.
  - Справочник тегов (названия по-русски): `POST /playliner/api/v1/init` → `data.tags`.
  - В статьях **нет URL шопов**: ни в полях, ни в тексте. Адрес виден только на части скриншотов
    (`https://d18oqi28n7rpcm.cloudfront.net/images/...`).
- **AppMagic (компания Sensor Tower) показывает у приложений поле «Webshops»** (за логином).
  Вероятно, у ST уже есть база адресов шопов — спросить, прежде чем собирать вручную.
- **Браузер.** Используем **Claude in Chrome** (Chrome Дмитрия, где он залогинен в Sensor Tower).
  Работать в новой вкладке.

- **Доступ Claude к сайтам.** Allowlist для Claude (встроенный браузер, Claude in Chrome) ведут админы организаций Claude — Stefan Lynggaard (а также Ray Cheung, Eddie Hoang).
  Просят в Slack #bt-ai-assistants-claude-and-llms, тегнув Стефана и **указав свою организацию** (он сам об этом просил). Прецеденты: staging1.sensortower.com (Yuh-Jia Lim, 03.11.2026 — добавили в тот же день), Google Alerts (Sui Lian Chua, 05.11.2026).
  **Организация Дмитрия в Claude — «Sensor Tower Beta»** (видно в claude.ai, 08.12.2026). Организаций три: Alpha, Beta, Gamma (раньше Sensor Tower I / II).
  Коннектор Slack Дмитрию не подключить — ставят только App Managers рабочего пространства; Slack смотрим через Claude in Chrome.

## Что выяснили при проверке шопов (07.12.2026)
- **Почти везде офферы видны только после входа.** Без входа: Playtika — Hot Deals; Monopoly Bingo — бесплатный подарок;
  Huuuge — способы оплаты. Остальные — ничего. **Боту нужны тестовые аккаунты**, это главный вопрос к Алене.
- **Способы входа разные:** Facebook (Coin Master, Huuuge, Yahtzee), Scopely ID (Yahtzee), Apple / приложение (Huuuge),
  **QR-код с телефона с игрой (G5) — сложнее всего автоматизировать.** У Coin Master клуб доступен только с 210-й деревни.
- **Страны:** у Playtika есть выбор страны (флаг), у Monopoly Bingo локаль в адресе (`/en-us/`), G5 сам подстраивает язык.
  Зависят ли цены от IP — не проверяли.
- **Платформа видна по перенаправлениям:** Huuuge → utm `appcharge_...` → Appcharge. Бот может определять платформу сам
  (адреса перенаправлений, скрипты на странице).
- Общие шопы издателей: Playtika (Board Kings, WSOP, Pirate Kings), G5 (Hidden City, Sherlock, Jewels of Rome…),
  порталы Scopely похожи друг на друга — один сценарий входа на несколько игр.
