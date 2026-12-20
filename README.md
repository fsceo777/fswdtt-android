# fsWDTT для Android

Клиент fsWDTT от FS VPN: интернет при ограничениях мобильной связи, трафик идёт под видом видеозвонка.

**Скачать:** [fswdtt-universal.apk](../../releases/latest/download/fswdtt-universal.apk) (подходит для большинства телефонов) или раздел [Releases](../../releases/latest).
**Доступ, ссылки для подключения и поддержка:** [@fsociety_VPN_bot](https://t.me/fsociety_VPN_bot).

## Откуда код

fsWDTT собран на основе открытого проекта **qWDTT**
([SpaceNeuroX/proxy-turn-vk-android](https://github.com/SpaceNeuroX/proxy-turn-vk-android)),
который сам является форком [amurcanov/proxy-turn-vk-android](https://github.com/amurcanov/proxy-turn-vk-android).
Лицензия: [GNU GPL v3](LICENSE), как у оригинала. Спасибо авторам.

Наши изменения — только в папке [`fs/`](fs):

- `fs/apply.py` — накладывает правки на код автора: имя fsWDTT, свой идентификатор приложения
  (`net.fsvpn.wdtt`, ставится рядом с оригиналом), ссылки на наш бот вместо сторонних,
  без окна пожертвований, проверка обновлений из этого репозитория, значок FS VPN;
- `fs/make_icons.py`, `fs/logo.png`, `fs/icon/` — значки;
- `fs/workflows/` — сборка и автоматическое обновление.

Схемы ссылок `qwdtt://` / `wdtt://` и форматы файлов не меняются.

## Как обновляется

Workflow `fswdtt-sync` раз в несколько часов проверяет релизы автора. Если вышла новая версия,
он берёт её код, запускает `fs/apply.py`, коммитит в `main`, ставит тот же тег и запускает
`fswdtt-release`: подписанные APK публикуются в Releases, приложение предложит обновиться само.

Собрать вручную: тег `vX.Y.Z` (должен совпадать с `versionName`) или Actions → fsWDTT release → Run workflow.
