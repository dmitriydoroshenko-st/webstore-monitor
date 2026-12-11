# Статус реестра 144 игр

Реестр — Claude Sheet (ссылка в CLAUDE.md) и копия `registry/all-games.csv`. Шопы, которые снимает бот, — `registry/shops/`.

## Статус реестра (07.12.2026)

Адреса топ-20 проверены вручную (Дмитрий открывал в Chrome, итог в Sheet и `registry/all-games.csv`, колонка «Адрес вебшопа»).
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
