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
- **Все снимки — через VPN Surfshark, в том числе UA (сервер Kyiv)** (решение Дмитрия 10.12.2026); порядок — `docs/capture-procedure.md`.
- На пилоте бот сообщает **все** изменения; что важно, а что шум — решаем по первым отчётам вместе с Аленой (вопрос о приоритетах заранее не задаём).

## Где что лежит

| Что | Где |
|---|---|
| Тестовые шопы: адрес, вход, аккаунт, статус, блокеры | `registry/shops/<игра>.yaml`, сводка — `python3 bot/status.py` |
| Подробности и история изменений по игре | `docs/games/<игра>.md` |
| **Стандарт съёмки** (по странам, через Surfshark) | `docs/capture-procedure.md`, план — `python3 bot/status.py --plan` |
| Снимки (не в git) | `snapshots/<игра>/<страна>/<дата>/catalog.json` + `raw.txt`, формат — `bot/snapshot-format.md` |
| Сравнение снимков | `python3 bot/compare.py --all` |
| Дневные отчёты (в git) | `reports/<ГГГГ-ММ-ДД>.md`: «Итог» (пишет Claude) + «Подробно» (вывод compare.py) |
| Реестр 144 игр | Claude Sheet + `data/webshops.csv`, статус — `docs/registry.md` |
| Архитектура бота (черновик) | `docs/architecture.md` |
| Технические находки (Playliner API, браузер, доступ к сайтам) | `docs/findings.md` |
| История allowlist | `docs/allowlist.md` |
| Журнал сессий | `docs/journal.md` |
| Вопросы Алене / черновики сообщений (не в git) | `notes/questions-for-alena.md` / `notes/outbox/<ГГГГ-ММ>/<дата>_<кому>.md` |

Один slug игры (латиница через дефис) — во всех папках. Структура рассчитана на рост до 40 игр (план 10.12.2026);
впереди — `publishers/` и `bot/capture/` (сценарии съёмки по издателям/платформам): когда решим, где запускать бота, и дойдём до Playtika/G5.

## Ссылки

- Реестр шопов (Claude Sheet): https://claude.ai/artifact/ESMVE12TtibXwo9Rz175cp
- GitHub (приватный): https://github.com/dmitriydoroshenko-st/webstore-monitor
- Лента Playliner по тегу: https://app.sensortower.com/playliner#feed/all/sort=date&v=1&gl=on&t=1056

## Открытые вопросы к Алене

См. `notes/questions-for-alena.md`.

## Что дальше

0. **Статус тестового набора — `python3 bot/status.py`** (карточки `registry/shops/<игра>.yaml`, подробности и история по игре — `docs/games/<игра>.md`).
   На 10.12.2026: ✅ Monopoly Bingo (User ID; UA + US), ✅ Huuuge (FB2, только Claude in Chrome; UA + US); ✅ Pokémon GO (US, через VPN, без входа); ⛔ Zynga Poker (allowlist Claude; входит только игра на телефоне — проверяем свежую ссылку с `zt=` от Dima; см. `docs/games/zynga-poker.md`); ⏸ Monopoly GO (вне теста, нужен Tycoon Club).
   **VPN есть (10.12.2026): Surfshark, расширение в Chrome, вход через Dima Prymak** — дал Dima: Log in → Log in with another device → код (живёт ~5 мин) отправить Dima, он подтверждает. Расширение действует только на Chrome (Slack и пр. не трогает). Снимаем **всё через VPN**, страна снимка = страна VPN (UA — Kyiv). Страну переключает Дмитрий.
   **Ждём:** Mateusz — allowlist store.zyngapoker.com; Dima — свежая ссылка Zynga Poker с телефона (10.12) и новые игровые аккаунты на одном ФБ (просили 09.12 для 5 тестовых игр, для Monopoly GO — с Tycoon Club).
   Вне теста, но всплывали: DoubleDown (doubledowncasino.com, магазин в браузерной игре, Xsolla, заблокирован политикой), Lightning Link (адрес шопа не найден — спросить Dima).
0а. **Порядок дня съёмки** (вариант «В», решение Дмитрия 10.12.2026):
   1) снять шопы по `docs/capture-procedure.md` (по странам, через Surfshark) → `snapshots/<игра>/<страна>/<дата>/catalog.json` + `raw.txt`;
   2) `python3 bot/compare.py --all --save` → `reports/<дата>.md` (заготовка «Итога» + «Подробно»; повторный запуск «Итог» не трогает);
   3) прочитать «Подробно», написать «Итог»: что реально изменилось по каждой игре и стране, что — шум метода;
   4) по каждой игре с изменениями — строка в `docs/games/<игра>.md` → «История изменений» со ссылкой на отчёт;
   5) «Итог» — ответом Дмитрию в чат (этап 1). Старые файлы снимков — `snapshots/_legacy/` (удалить, когда схема устоится).
   **Следующий шаг: 11.12.2026 первый прогон по стандарту** — UA (Surfshark Kyiv) и US: Bingo, Huuuge, Pokémon GO (проверить, пускает ли он IP Surfshark Kyiv). Первое сравнение без шума метода; у Huuuge выяснить, офферы от 10.12 — по времени или по стране. Результаты по играм — в `docs/games/`.

1. **Алена.** Ждём ответа на `notes/outbox/2026-12/2026-12-07_alena.md` (аккаунты и страны); подготовлено второе — `2026-12-08_alena.md` (48 игр, 35 сайтов, проблема доступа Claude). Если Дмитрий не отправил — напомнить. Можно показать первые отчёты по Bingo и Huuuge.
2. **Доступ.** 4 из 5 тестовых доменов открываются (история — `docs/allowlist.md`). Без ответа: Stefan Lynggaard — 39 доменов (08.12, #bt-ai-assistants-claude-and-llms); Mateusz — store.zyngapoker.com. Прочитать ответ FreshService по тикету Дмитрия.
3. **Страны.** UA/US: каталог Bingo одинаковый, цены UA ≈ на 20% выше (10.12). Какие ещё страны нужны — вопрос к Алене.
4. **Где запускать бота** (Playwright локально у Дмитрия или в облаке) — решить после VPN и доступа.
5. ~~Данные «Webshops» в AppMagic~~ — отложено до окончания тестового этапа.
