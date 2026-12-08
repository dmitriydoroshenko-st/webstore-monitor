# Сообщение Stefan Lynggaard в #bt-ai-assistants-claude-and-llms, черновик от 08.12.2026

Hi @Stefan Lynggaard! Could you add some domains to Claude's allowlist for the **Sensor Tower Beta** org?

I'm building a bot for the Playliner team (task from Alena Doroshenko, approved by Kirill Razumovskiy) that tracks changes in mobile games' D2C webshops by country. Right now both the built-in browser and Claude in Chrome show "This site is blocked by your organization's policy" on these shops (e.g. store.pokemongo.com).

Domains:
store.pokemongo.com, shop.playtika.com, monopolybingogame.com, webstore.huuugecasino.com, shop.huuugecasino.com, playyahtzee.com, shop.coinmaster.com, matchmasters.com, store.matchmasters.com, store.g5.com, store.supercell.com, store.zynga.com, store.king.com, redeem.king.com, monopolygo.com, stumbleguys.com, store.centurygames.com, store.lilith.com, store.farlightgames.com, store.callofdutymobile.com, midasbuy.com, www.midasbuy.com, sdk.hoyoverse.com, store.fcm.ea.com, store.galaxy-of-heroes.starwars.ea.com, store.playdemic.com, efootball.codashop.com, ww.bandainamcoentwebstore.com, store.mattel163.com, store.lastwar.com, store.last-z.com, pay.darkwar-survival.com, pay.37games.com, pc.evony.com, store.totalbattle.com, empiresandpuzzles.com, mergedragons.com, shop.mergemansion.com, onestate.com

Two questions:
1. The shops also load content from payment platforms (Appcharge, Xsolla, etc.) and login providers (Facebook, Apple, Google). Do those need to be allowlisted separately?
2. We still don't know the shop URLs for ~80 more games, so the list will keep growing. Would it be possible to allow all sites for my account for the duration of the project, or is it better to send new domains in batches?

Thanks!
