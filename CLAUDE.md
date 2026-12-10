# Webstore Monitor — паспорт проекта

> Новый диалог: прочитай этот файл целиком, запусти `python3 bot/status.py`, загляни в конец `docs/journal.md`. По конкретной игре — `docs/games/<игра>.md`; общие находки — `docs/findings.md`.
> Проект — git-репозиторий. **Коммитить только по команде Дмитрия** — сам не коммить, по ходу работы только меняй файлы. **После каждого коммита сразу пушь** (`git push`), отдельной команды на пуш не ждать. Секреты (прокси, аккаунты) — только в `.env`, он в .gitignore.
> **Как коммитить и пушить из Cowork** (с компьютера Дмитрия `git push` заблокирован, работают только clone и fetch):
> 1. Перед коммитом запросить разрешение на удаление в папке проекта (`device_request_delete_permission`), иначе git оставит `.lock`-файлы в `.git`. Если они уже остались от прошлых команд, удалить их.
> 2. Закоммитить локально (`device_bash`), затем `git format-patch origin/main..HEAD -o .tmp_patch`.
> 3. Подключить репозиторий в облаке (`add_repo` с доступом push), сделать `git clone --depth 1` в `/home/claude/webstore-monitor`, перенести патч (`device_stage_files`) и применить его: `git -c user.name="Dmitriy Doroshenko" -c user.email=dmitriy.doroshenko@sensortower.com am --committer-date-is-author-date <патч>`. Потом `git -c push.negotiate=true push origin HEAD:main`.
> 4. На компьютере: удалить `.tmp_patch`, затем `git fetch` и `git reset --soft origin/main`. Хэш на GitHub будет другим, но содержимое то же.
> Если пишешь Дмитрию текст на английском (сообщение, письмо, пост), **всегда сразу давай рядом перевод на русский**.
> В конце каждой сессии допиши 2–3 строки в `docs/journal.md` и обнови «Что дальше».

## Задача

Поставлена Аленой Дорошенко (Slack): придумать, как автоматизировать проверку всех вебсторов ботом —
отслеживать изменения, которые происходят в вебсторах, причём по разным странам.

**Как мы её понимаем.** «Вебсторы» — это D2C-вебшопы мобильных игр (магазины на сайте, где игрок
покупает валюту/офферы мимо App Store и Google Play). Аналитики Sensor Tower пишут о них статьи в
Playliner под тегом «Webstore and other D2C». Бот должен находить изменения в этих шопах
(новые ивенты, офферы, цены, валюты, бонусы, способы оплаты) отдельно по странам и экономить
аналитикам ручной обход.

## Решения

- Источник списка игр — лента Playliner по тегу 1056 («Webstore и другие D2C»): 361 статья, 144 игры
  (на 07.12.2026).
- Реестр шопов ведём в Claude Sheet (ссылка ниже) — его удобно смотреть команде. В `data/` лежит копия, статус — `docs/registry.md`.
- Пилот — на топе игр по числу статей за последние месяцы, не на всех 144.
- **Этап 1 (тестовый): результат — просто ответ в чате** (без Slack и черновиков статей). Решение Дмитрия, 07.12.2026.
- Вопрос про данные «Webshops» в AppMagic отложен до окончания тестового этапа.
- **Тестовый набор — 5 шопов из запроса Алены на allowlist** (решение Дмитрия, 08.12.2026): store.zynga.com (Zynga Poker), store.pokemongo.com,
  monopolygo.com, monopolybingogame.com, webstore.huuugecasino.com. Lightning Link и DoubleDown в тест не входят.
- **Тестовый аккаунт — один: Facebook FB2 (Lilit Bass)** (решение Дмитрия 08–09.12.2026, данные в `.env`). Игры теста: Monopoly Bingo (вход по User ID, тоже в `.env`), Huuuge, Zynga Poker, Pokémon GO.
  Monopoly GO в тест не входит (у Lilit нет Tycoon Club; снимок под FB4 от 09.12 оставлен на будущее). FB1, FB3, FB4 удалены из `.env` 10.12.2026 — при необходимости спросить у Dima. Один бот, а не бот на каждого тестировщика.
- На пилоте бот сообщает **все** изменения; что важно, а что шум — решаем по первым отчётам вместе с Аленой (вопрос о приоритетах заранее не задаём).

## Где что лежит

| Что | Где |
|---|---|
| Тестовые шопы: адрес, вход, аккаунт, статус, блокеры | `registry/shops/<игра>.yaml`, сводка — `python3 bot/status.py` |
| Подробности и история изменений по игре | `docs/games/<игра>.md` |
| Снимки (не в git) | `snapshots/<игра>/<страна>/<дата>/catalog.json` + `raw.txt`, формат — `bot/snapshot-format.md` |
| Сравнение снимков | `python3 bot/compare.py --all` |
| Реестр 144 игр | Claude Sheet + `data/webshops.csv`, статус — `docs/registry.md` |
| Архитектура бота (черновик) | `docs/architecture.md` |
| Технические находки (Playliner API, браузер, доступ к сайтам) | `docs/findings.md` |
| История allowlist | `docs/allowlist.md` |
| Журнал сессий | `docs/journal.md` |
| Вопросы Алене / черновики сообщений (не в git) | `notes/questions-for-alena.md` / `notes/outbox/<ГГГГ-ММ>/<дата>_<кому>.md` |

Один slug игры (латиница через дефис) — во всех папках. Структура рассчитана на рост до 40 игр (план 10.12.2026);
впереди шаг 4 — `publishers/` и `bot/capture/` (сценарии съёмки по издателям/платформам) и `reports/<дата>.md`.

## Ссылки

- Реестр шопов (Claude Sheet): https://claude.ai/artifact/ESMVE12TtibXwo9Rz175cp
- GitHub (приватный): https://github.com/dmitriydoroshenko-st/webstore-monitor
- Лента Playliner по тегу: https://app.sensortower.com/playliner#feed/all/sort=date&v=1&gl=on&t=1056

## Открытые вопросы к Алене

См. `notes/questions-for-alena.md`.

## Что дальше

0. **Статус тестового набора — `python3 bot/status.py`** (карточки `registry/shops/<игра>.yaml`, подробности и история по игре — `docs/games/<игра>.md`).
   На 10.12.2026: ✅ Monopoly Bingo (User ID), ✅ Huuuge (FB2, только Claude in Chrome); ⛔ Zynga Poker (allowlist + провайдер Vega + QR через Dima); ⛔ Pokémon GO (403 по IP); ⏸ Monopoly GO (вне теста, нужен Tycoon Club).
   **Главный блокер — VPN/прокси другой страны** (Pokémon GO, Zynga Poker, сравнение по странам). Спросить, есть ли корпоративный VPN.
   **Ждём:** Mateusz — allowlist store.zyngapoker.com; Dima — решение по QR для Zynga и новые игровые аккаунты на одном ФБ (просили 09.12 для 5 тестовых игр, для Monopoly GO — с Tycoon Club).
   Вне теста, но всплывали: DoubleDown (doubledowncasino.com, магазин в браузерной игре, Xsolla, заблокирован политикой), Lightning Link (адрес шопа не найден — спросить Dima).
0а. **Съёмка и сравнение.** Снимки — `snapshots/<игра>/<страна>/<дата>/catalog.json` + `raw.txt` (полный текст страницы, сохранять всегда), формат — `bot/snapshot-format.md`. Сравнение двух последних снимков: `python3 bot/compare.py --all` (или `… monopoly-bingo UA`). Старые файлы — `snapshots/_legacy/` (удалить, когда схема устоится).
   **Следующий шаг: снять Monopoly Bingo и Huuuge 11.12.2026** по новому правилу (с `raw.txt`) — первое сравнение без шума метода. Результаты по играм — в `docs/games/`.

1. **Алена.** Ждём ответа на `notes/outbox/2026-12/2026-12-07_alena.md` (аккаунты и страны); подготовлено второе — `2026-12-08_alena.md` (48 игр, 35 сайтов, проблема доступа Claude). Если Дмитрий не отправил — напомнить. Можно показать первые отчёты по Bingo и Huuuge.
2. **Доступ.** 4 из 5 тестовых доменов открываются (история — `docs/allowlist.md`). Без ответа: Stefan Lynggaard — 39 доменов (08.12, #bt-ai-assistants-claude-and-llms); Mateusz — store.zyngapoker.com. Прочитать ответ FreshService по тикету Дмитрия.
3. **Страны.** Проверить, меняются ли цены и валюта при смене страны (Playtika — флаг, Monopoly Bingo — `/de-de/`) — после появления VPN.
4. **Где запускать бота** (Playwright локально у Дмитрия или в облаке) — решить после VPN и доступа.
5. ~~Данные «Webshops» в AppMagic~~ — отложено до окончания тестового этапа.
