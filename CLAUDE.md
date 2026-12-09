# Webstore Monitor — паспорт проекта

> Новый диалог: прочитай этот файл целиком, потом `notes/` и раздел «Что дальше».
> Проект — git-репозиторий. **Коммитить только по команде Дмитрия** — сам не коммить, по ходу работы только меняй файлы. **После каждого коммита сразу пушь** (`git push`), отдельной команды на пуш не ждать. Секреты (прокси, аккаунты) — только в `.env`, он в .gitignore.
> **Как коммитить и пушить из Cowork** (с компьютера Дмитрия `git push` заблокирован, работают только clone и fetch):
> 1. Перед коммитом запросить разрешение на удаление в папке проекта (`device_request_delete_permission`), иначе git оставит `.lock`-файлы в `.git`. Если они уже остались от прошлых команд, удалить их.
> 2. Закоммитить локально (`device_bash`), затем `git format-patch origin/main..HEAD -o .tmp_patch`.
> 3. Подключить репозиторий в облаке (`add_repo` с доступом push), сделать `git clone --depth 1` в `/home/claude/webstore-monitor`, перенести патч (`device_stage_files`) и применить его: `git -c user.name="Dmitriy Doroshenko" -c user.email=dmitriy.doroshenko@sensortower.com am --committer-date-is-author-date <патч>`. Потом `git -c push.negotiate=true push origin HEAD:main`.
> 4. На компьютере: удалить `.tmp_patch`, затем `git fetch` и `git reset --soft origin/main`. Хэш на GitHub будет другим, но содержимое то же.
> Если пишешь Дмитрию текст на английском (сообщение, письмо, пост), **всегда сразу давай рядом перевод на русский**.
> В конце каждой сессии допиши 2–3 строки в «Журнал» и обнови «Что дальше».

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
- Реестр шопов ведём в Claude Sheet (ссылка ниже) — его удобно смотреть команде. В `data/` лежит копия.
- Пилот — на топе игр по числу статей за последние месяцы, не на всех 144.
- **Этап 1 (тестовый): результат — просто ответ в чате** (без Slack и черновиков статей). Решение Дмитрия, 07.12.2026.
- Вопрос про данные «Webshops» в AppMagic отложен до окончания тестового этапа.
- **Тестовый набор — 5 шопов из запроса Алены на allowlist** (решение Дмитрия, 08.12.2026): store.zynga.com (Zynga Poker), store.pokemongo.com,
  monopolygo.com, monopolybingogame.com, webstore.huuugecasino.com. Lightning Link и DoubleDown в тест не входят.
- **Один общий тестовый аккаунт на все игры** (решение 08.12.2026): Facebook FB2 (данные в `.env`). На нём уже Monopoly Bingo, Monopoly GO, Huuuge Casino;
  Zynga Poker и Pokémon GO Dima Prymak добавит и отпишется. FB1 и FB3 больше не нужны. Значит, делаем один бот, а не бот на каждого тестировщика.
- На пилоте бот сообщает **все** изменения; что важно, а что шум — решаем по первым отчётам вместе с Аленой (вопрос о приоритетах заранее не задаём).

## Архитектура (черновик)

1. **Реестр**: игра → URL шопа → платформа → нужен ли логин (Player ID) → тестовый аккаунт → страны.
2. **Обход**: Playwright (headless), для каждой страны свой прокси/VPN — цены, валюта и методы оплаты
   зависят от IP. Сравнивать всегда с одного и того же аккаунта (персональные офферы).
3. **Снимок**: JSON каталога (перехват API-ответа шопа — у платформ вроде Xsolla/Appcharge/Stash/
   Aghanim каталог приходит одним запросом) + скриншоты. Хранить с датой и страной.
4. **Сравнение**: точное — по JSON (офферы, цены, бонусы, оплата); смысловое — пара скриншотов
   «до/после» в vision-модель («что изменилось в магазине?»). Фильтр шума: алерт, если изменение
   держится 2 запуска.
5. **Выход**: дайджест в Slack по игре и стране со скриншотами → позже черновик статьи в формате
   Playliner (заголовок, описание, скриншот с выделением). Теги Playliner («Прямой платеж: Google»,
   «Изменение экономики», «Акция: распродажа»…) — готовые категории изменений.

**Этапы**: 0 — реестр (мы здесь) → 1 — пилот 5 игр × 3 страны, ручной запуск → 2 — расписание и все
приоритетные игры → 3 — черновики статей.

## Технические находки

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

## Ссылки

- Реестр шопов (Claude Sheet): https://claude.ai/artifact/ESMVE12TtibXwo9Rz175cp
- GitHub (приватный): https://github.com/dmitriydoroshenko-st/webstore-monitor
- Лента Playliner по тегу: https://app.sensortower.com/playliner#feed/all/sort=date&v=1&gl=on&t=1056

## Статус реестра (07.12.2026)

Адреса топ-20 проверены вручную (Дмитрий открывал в Chrome, итог в Sheet и `data/webshops.csv`, колонка «Адрес вебшопа»).
- **Подтверждено (8 + WSOP):** Coin Master — shop.coinmaster.com; Match Masters — matchmasters.com;
  Board Kings (и WSOP, Pirate Kings) — shop.playtika.com; Monopoly Bingo — monopolybingogame.com/en-us/catalog/main;
  Yahtzee — playyahtzee.com; Hidden City и Sherlock — store.g5.com; Huuuge — webstore.huuugecasino.com/vip.
- **Отпали (2):** Solitaire Grand Harvest (в магазине Playtika его нет); Royal Match (royalmatch.com/play ведёт в App Store).
- **Шоп есть, адрес не найден:** June's Journey, Disney Solitaire (запущен 18.11.2026), Lightning Link.
- **Не найдено ничего:** Jackpot World, Cash Tornado, Word Connect, Cooking Madness, Screw Jam. Alice's Dream — адрес обрезан.
- Clockmaker: магазин в браузерной версии игры, отдельного шопа нет.
- **Pokémon GO — store.pokemongo.com** (добавлен 08.12.2026 по предложению Станислава Минасова). Почти весь каталог виден **без входа**:
  PokéCoins с бонусами, GO Pass Deluxe, тикеты, наборы предметов, с ценами. После входа видны только «Recommended For You», «Daily Bundles» и Reward Road.
  Цены показаны в «$» без кода валюты, выбора страны на странице нет (только язык) — цена, вероятно, зависит от IP. Платформа на странице не указана.
  Проверено через WebFetch: в Claude in Chrome домен заблокирован политикой организации (08.12.2026) — посмотреть глазами и перехватить API каталога при первом запуске.

**Дополнение 08.12.2026:** по каталогу Pocket Gamer (pocketgamer.com/store-directory) и веб-поиску нашли ещё 46 записей (≈36 адресов подтверждено источником,
4 Zynga — «вероятно store.zynga.com», 4 — шоп есть, адрес не найден). Без адреса осталась 81 игра. AppMagic недоступен (нет доступа у Дмитрия).

### Что выяснили при проверке (важно для архитектуры)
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

## Открытые вопросы к Алене

См. `notes/questions-for-alena.md`.

## Что дальше

0. **✅ Пришли тестовые аккаунты (08.12.2026, Dima Prymak, Slack DM)** — 3 аккаунта Facebook, логины/пароли в `.env` (FB1–FB3):
   FB1 — Monopoly Bingo, Monopoly Go; FB2 — Lightning Link, DoubleDown, Monopoly Go; FB3 — Zynga Poker. Один ФБ на все игры не получится.
   Для входа нужен **facebook.com в allowlist** (проверить) и, вероятно, код по SMS/подтверждение на телефоне — Dima Prymak.
   Адреса шопов Lightning Link и DoubleDown пока не найдены — спросить у Dima.
   **Проверка 08.12.2026 (Claude in Chrome):** facebook.com открывается. **Monopoly Bingo — входа через ФБ нет**, только поле **User ID** (из меню игры) → нужен User ID от Dima, а не ФБ.
   **Monopoly GO** (monopolygo.com, разделы Home / News / Reward Codes) — кнопка «Sign in with Facebook» ведёт на facebook.com/login.php; вход через защищённую карточку не состоялся — Дмитрий входит сам на странице.
   **Zynga Poker** (store.zynga.com) — на сайте только QR-код («Scan the QR code with the device you use to play the game»), входа через ФБ нет → нужен телефон с Zynga Poker, где вошли через FB3 (Dima сканирует QR).
   **DoubleDown** — по Playliner магазин в браузерной версии игры (doubledowncasino.com, оплата через Xsolla); домен **заблокирован политикой** в Claude in Chrome — добавить в запрос на allowlist.
   **Lightning Link** — адрес шопа так и не найден (веб-поиск 08.12.2026 ничего не дал) — спросить у Dima.
   **Monopoly GO, вход FB1:** пароль принят (аккаунт «Joy Fince»), но Facebook требует подтверждение на другом устройстве (телефон Dima, «нажми 65») или SMS — отложили.
   **✅ Monopoly Bingo — вошли по User ID (08.12.2026).** После входа виден весь магазин: клуб лояльности The Capital Club (очки за покупки), ежедневный подарок,
   3 First Time Offers (−20/30/50%), 4 Web Exclusive Offers (Capital Club), 9 пакетов Cash и 8 пакетов Gems. **Цены в гривнах при `/en-us/` в адресе → валюта по IP, не по локали.**
   Каталог — в HTML страницы (Next.js), отдельного API нет (только `/api/loyalty/*`). Вход сохраняется после перезагрузки. Первый снимок — `snapshots/monopoly-bingo/2026-12-08_UA.json`.
   Бот только смотрит: «Claim» и покупки не нажимать.
   **Monopoly GO — вошли под FB2 (аккаунт «Lilit Bass», 08.12.2026)**: Дмитрий ввёл логин/пароль сам, подтверждение на телефоне не понадобилось, потом «Continue as Lilit».
   Но на monopolygo.com **магазина нет**: только Home, Profile, Tycoon Stats, News, Album, Reward Codes. Веб-стор Monopoly GO — **Tycoon Club, только по приглашению** (по реестру);
   этот игрок не приглашён → для теста Monopoly GO нужен игрок в Tycoon Club. Пароль FB2 Dima сменил 08.12.2026 17:09 (новый — в `.env`).
   **Все проблемы собраны в одно сообщение Dima** — `notes/message-to-dima-2026-12-08.md`. **Dima ответил (08.12.2026 15:37): User ID для Monopoly Bingo прислал, для Huuuge — аккаунт FB2.** Всё в `.env`. Monopoly GO (подтверждение входа) и Zynga Poker (QR) — ещё не обсуждали. DoubleDown — добавить в запрос на allowlist.
1. **Ждём ответа Алены** на сообщение `notes/message-to-alena-2026-12-07.md` (аккаунты для 5 игр и страны).
   Если Дмитрий ещё не отправил — напомнить. Если таблицу надо показать Алене — Дмитрий открывает доступ к Sheet.
1а. Подготовили второе сообщение Алене — список найденных сторов (48 игр, 35 сайтов) и проблема с доступом Claude к шопам (`notes/message-to-alena-2026-12-08.md`).
2. ~~Предварительный набор для тестовой версии:~~ (заменён 08.12.2026 — тестовый набор = 5 доменов Алены, см. «Решения») Board Kings, Monopoly Bingo, Huuuge, Yahtzee, Coin Master
   **+ Pokémon GO** (контрольная игра без входа, предложил Станислав Минасов 07.12.2026). Игры без аккаунтов заменить другими из подтверждённых.
3. Пока ждём ответа — можно начинать с **Pokémon GO** (store.pokemongo.com, каталог целиком без входа) и **Board Kings** (shop.playtika.com, Hot Deals без входа).
   Но встроенный браузер Claude шопы не открывает — сначала решить, где запускать бота
   (локально у Дмитрия через Playwright или после того, как IT разрешит домены).
4. **Ждём ответа Stefan Lynggaard** на запрос allowlist (39 доменов, орг. Sensor Tower Beta) — отправлен 08.12.2026 в 12:57 в #bt-ai-assistants-claude-and-llms, текст в `notes/message-to-stefan-2026-12-08.md`.
   **Обновление 08.12.2026:** Алена параллельно попросила в #bt-general добавить 5 доменов для Дмитрия (store.zynga.com, store.pokemongo.com, monopolygo.com, monopolybingogame.com, webstore.huuugecasino.com). Mateusz Powałowski запросил одобрение у Milton Yates — тот ответил «fine with me». Пришёл ответ FreshService по тикету Дмитрия — прочитать.
   **✅ Allowlist заработал (08.12.2026, вторая попытка Mateusz — «added in the wrong option at the beginning»).** Во встроенном браузере Claude открываются webstore.huuugecasino.com (экран входа: приложение / Facebook / Apple + FAQ), store.zynga.com (список игр, вход по QR-коду с телефона), monopolybingogame.com (редирект на /ru-ru), monopolygo.com. **store.pokemongo.com отдаёт 403 Forbidden от самого сайта** (политика уже не блокирует) — вероятно, защита от ботов или гео; в Claude in Chrome (проверено 08.12.2026) — тоже 403, а остальные 4 домена открываются. Через WebFetch (облако Anthropic, США) страница отдавалась — похоже на блокировку по IP/региону Дмитрия. Для Pokémon GO нужен прокси/VPN другой страны или запуск не с IP Дмитрия.
   **Проверка 08.12.2026 (после «I added to white list all domains» от Mateusz):** во встроенном браузере Claude все 5 доменов по-прежнему «blocked by your organization's policy»; в Claude in Chrome тоже все 5 «blocked by your organization's policy» (проверено повторно в тот же день). Дмитрий написал Mateusz в треде #bt-general (08.12.2026) — ждём ответа. Изначально планировали спросить Mateusz, в какой список добавлены домены (нужен allowlist Claude для орг. Sensor Tower Beta).
   Как добавит — проверить store.pokemongo.com в Claude in Chrome и начать с Pokémon GO и Board Kings. Если спросит про платёжные/логин-домены — собрать их при первом открытии шопов.
   Предыстория: **Алена спросила Кирилла Разумовского, можно ли просить доступ у Сенсора, — он ответил «Да, можем» (08.12.2026).** Дальше — узнать у Кирилла, кто подаёт запрос и куда (тикет в FreshService?), и отправить список доменов из `notes/message-to-it-2026-12-08.md`.
   Спросить IT про домены шопов — для Claude и для будущего бота. **Claude in Chrome тоже блокирует шопы** политикой организации (проверено на store.pokemongo.com 08.12.2026), не только встроенный браузер.
5. Проверить, меняются ли цены и валюта при смене страны (Playtika — флаг, Monopoly Bingo — `/de-de/`).
6. ~~Спросить про данные «Webshops» в AppMagic~~ — отложено до окончания тестового этапа.

## Журнал

- 07.12.2026 — Разобрали задачу. Выгрузили 361 статью Playliner (тег 1056) → 144 игры, реестр в Sheet.
  Нашли адреса для части топ-20. Нашли поле «Webshops» в AppMagic. Завели эту папку и git-репозиторий, запушили на GitHub (dmitriydoroshenko-st/webstore-monitor, ветка main).
- 07.12.2026 — Проверили вручную адреса топ-20: 8 подтверждено, 2 отпали. Выяснили, что офферы почти везде за входом;
  нашли платформу Appcharge у Huuuge.
- 07.12.2026 — Решили: на этапе 1 результат — ответ в чате, бот сообщает все изменения, AppMagic отложен.
  Подготовили сообщение Алене с 5 играми для тестовой версии и двумя вопросами (аккаунты, страны) — `notes/message-to-alena-2026-12-07.md`.
- 08.12.2026 — По предложению Станислава Минасова добавили Pokémon GO (store.pokemongo.com) в тестовый набор как игру без входа.
  Проверили: каталог и цены видны без логина, за входом только персональные разделы. Обновили `data/webshops.csv`.
- 08.12.2026 — Claude in Chrome тоже не открывает шопы (политика организации). Написали `bot/snapshot.py`: снимок шопа через Playwright
  (JSON-ответы, скриншот, текст, список доменов); по решению Дмитрия Playwright пока убрали — скрипт удалён, пакет и браузеры деинсталлированы.
  Составили сообщение в IT с 8 доменами шопов — `notes/message-to-it-2026-12-08.md`.
- 08.12.2026 — Собрали адреса шопов ещё для 46 игр (Sheet и CSV), письмо в IT — полный список из 38 доменов (`notes/message-to-it-2026-12-08.md`).
- 08.12.2026 — В треде #playliner-dev-ru Кирилл Разумовский подтвердил, что доступ к сайтам шопов можно запросить у Сенсора. Следующий шаг — уточнить у него, как подать запрос.
- 08.12.2026 — Выяснили, что доступ к сайтам для Claude даёт Stefan Lynggaard (организация Дмитрия — Sensor Tower Beta). Отправили ему запрос на allowlist шопов в #bt-ai-assistants-claude-and-llms.
- 08.12.2026 — Алена запросила в #bt-general allowlist 5 доменов шопов для Дмитрия; Milton Yates одобрил («fine with me»). Ждём, когда домены откроются, — проверить store.pokemongo.com в Claude in Chrome.
- 08.12.2026 — Mateusz Powałowski ответил, что добавил 5 доменов в белый список. Проверили во встроенном браузере Claude и в Claude in Chrome — все 5 всё ещё заблокированы политикой организации. Подготовили ответ Mateusz. Дмитрий отправил ответ в тред.
- 08.12.2026 — Mateusz исправил настройку allowlist. 4 из 5 доменов открываются во встроенном браузере; store.pokemongo.com — 403 от сайта. Zynga Store — вход по QR-коду, как у G5.
- 08.12.2026 — Повторно проверили в Claude in Chrome: 4 домена открываются, store.pokemongo.com — 403 и там (вероятно, гео по IP).
- 08.12.2026 — Dima Prymak прислал 3 тестовых аккаунта Facebook (Monopoly Bingo/Go, Lightning Link, DoubleDown, Zynga Poker). Сохранили в `.env`.
- 08.12.2026 — Проверили вход по аккаунтам Dima: напрямую через ФБ входит только Monopoly GO (нужно подтверждение на телефоне Dima); Bingo — User ID, Zynga Poker — QR, DoubleDown заблокирован, адреса Lightning Link нет. Сообщение Dima — `notes/message-to-dima-2026-12-08.md`.
- 08.12.2026 — Dima прислал User ID для Monopoly Bingo и аккаунт для Huuuge (FB2). Вошли в Monopoly Bingo, сняли первый снимок каталога (UA, гривны — валюта по IP).
- 08.12.2026 — Решили: один тестовый аккаунт (FB2) на все 5 игр; Dima добавит на него Zynga Poker и Pokémon GO.
- 08.12.2026 — Вошли в Monopoly GO под FB2 (Lilit Bass). Магазина на сайте нет — Tycoon Club только по приглашению.
