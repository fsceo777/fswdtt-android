#!/usr/bin/env python3
"""fsWDTT: накладывает правки FS VPN на чистые исходники qWDTT (SpaceNeuroX/proxy-turn-vk-android).

    python3 fs/apply.py <корень исходников>

Что делает:
  - имя приложения qWDTT -> fsWDTT, свой applicationId (ставится рядом с оригиналом);
  - чужие Telegram-боты/канал -> наш бот @fsociety_VPN_bot, второй чужой бот убирается;
  - окно доната не показывается;
  - проверка обновлений и кнопка GitHub -> наш репозиторий;
  - значок -> логотип FS VPN (fs/icon/*.webp, готовит make_icons.py);
  - схемы ссылок qwdtt:// и wdtt://, форматы файлов НЕ трогаем — ссылки из бота должны открываться.

Каждая правка проверяет, что нашла своё место. Если автор переименовал код — скрипт падает,
и версия с пропущенной чужой рекламой не соберётся. Повторный запуск безопасен.
"""
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
FS = Path(__file__).resolve().parent

APP_ID = "net.fsvpn.wdtt"
NAME = "fsWDTT"
BOT = "fsociety_VPN_bot"
REPO = "fsceo777/fswdtt-android"
UPSTREAM_REPO = "SpaceNeuroX/proxy-turn-vk-android"
FOREIGN = ("darkbit", "sidylink", "cloudtips", "CloudTips", "Поблагодарить разработчика")

J = ROOT / "app/src/main/java/com/wdtt/client"
problems: list[str] = []


def edit(rel: str | Path, fn, what: str) -> None:
    p = ROOT / rel if not isinstance(rel, Path) else rel
    old = p.read_text()
    new = fn(old)
    if new is None:
        problems.append(f"{p.relative_to(ROOT)}: не найдено место для «{what}»")
        return
    if new != old:
        p.write_text(new)


def sub_required(pattern: str, repl: str, *, count: int = 0, flags: int = 0, already: str | None = None):
    """Замена, которая обязана сработать (или уже сработала ранее — тогда в тексте есть `already`)."""
    def fn(text: str):
        new, n = re.subn(pattern, repl, text, count=count, flags=flags)
        if n == 0:
            return text if (already and already in text) else None
        return new
    return fn


def drop_button_with(marker: str, call: str = "Button(", lam: bool = True):
    """Удаляет целиком вызов `Button(...) { ... }` (или `call(...)` без лямбды), внутри которого marker."""
    def fn(text: str):
        if marker not in text:
            return text  # уже удалено
        while marker in text:
            i = text.index(marker)
            start = text.rfind(call, 0, i)
            if start < 0:
                return None
            line_start = text.rfind("\n", 0, start) + 1
            # аргументы (...)
            j = _match(text, text.index("(", start))
            end = j
            if lam:  # лямбда-содержимое { ... }
                k = j + 1
                while text[k] in " \t\r\n":
                    k += 1
                if text[k] != "{":
                    return None
                end = _match(text, k)
            if not (start < i < end):
                return None
            line_end = text.find("\n", end)
            text = text[:line_start] + text[line_end + 1:]
        return text
    return fn


def _match(text: str, pos: int) -> int:
    pairs = {"(": ")", "{": "}"}
    open_c, close_c = text[pos], pairs[text[pos]]
    depth, k, in_str = 0, pos, False
    while k < len(text):
        c = text[k]
        if in_str:
            if c == "\\":
                k += 2
                continue
            if c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif c == open_c:
            depth += 1
        elif c == close_c:
            depth -= 1
            if depth == 0:
                return k
        k += 1
    raise ValueError("unbalanced")


# 1. applicationId
edit("app/build.gradle.kts", sub_required(r'applicationId = "[^"]+"', f'applicationId = "{APP_ID}"'), "applicationId")

# 2. Имя в видимых местах (только строки/подписи, не схемы и не форматы)
for rel in ("app/src/main/AndroidManifest.xml", "app/src/main/res/values/strings.xml",
            "app/src/main/res/layout/tunnel_widget.xml"):
    edit(rel, lambda t: t.replace("qWDTT", NAME), "имя")
for p in J.rglob("*.kt"):
    # целые строковые литералы; строку «о программе» (там имя оригинала) не трогаем
    edit(p, lambda t: re.sub(r'"[^"\n]*"', lambda m: m.group(0) if "сборка FS VPN" in m.group(0)
                             else m.group(0).replace("qWDTT", NAME), t), "имя")

# 3. Ссылки и боты
bot_url = f"https://t.me/{BOT}"
edit(J / "AppLinks.kt", sub_required(r'TELEGRAM_CHANNEL = "[^"]+"', f'TELEGRAM_CHANNEL = "{bot_url}"'), "канал")
edit(J / "AppLinks.kt", sub_required(r'DONATE_URL = "[^"]+"', f'DONATE_URL = "{bot_url}"'), "донат")
for p in (J / "MainActivity.kt", J / "ui/profiles/ProfilesTab.kt", J / "ui/settings/SettingsTab.kt",
          J / "ui/SupportNoticeDialog.kt"):
    edit(p, drop_button_with("t.me/sidylinkbot"), "второй чужой бот")
    edit(p, lambda t: (t.replace("https://t.me/darkbit_vpnbot", bot_url)
                        .replace("https://t.me/darkbitVPN", bot_url)
                        .replace("🤖 @darkbit_vpnbot", f"🤖 @{BOT}")
                        .replace("📢 @darkbitVPN", f"🤖 @{BOT}")), "наш бот")

edit(J / "MainActivity.kt", sub_required(
    r"Вы можете получить готовые конфиги напрямую в этих Telegram-ботах:",
    "Доступ и готовые ссылки — в нашем Telegram-боте:", already="в нашем Telegram-боте"), "текст приветствия")
edit(J / "MainActivity.kt", sub_required(
    r"Все дальнейшие обновления и новости мы будем публиковать в нашем канале:",
    "Доступ, обновления и поддержка — в нашем боте:", already="поддержка — в нашем боте"), "текст канала")

# кнопка чаевых автору в настройках и подпись к ней
edit(J / "ui/settings/SettingsTab.kt", drop_button_with("pay.cloudtips.ru"), "кнопка чаевых")
edit(J / "ui/settings/SettingsTab.kt", drop_button_with("через CloudTips", call="Text(", lam=False), "подпись чаевых")

# 4. Окно доната не показываем
edit(J / "MainActivity.kt", sub_required(
    r"(supportShownFor < SettingsStore\.SUPPORT_NOTICE_VERSION_CODE\s*\)\s*\{\s*)showSupportNotice = true",
    r"\1showSupportNotice = false // fsWDTT: без окна доната", already="fsWDTT: без окна доната"), "окно доната")

# 5. Обновления и GitHub -> наш репозиторий
edit(J / "update/AppUpdate.kt", sub_required(re.escape(UPSTREAM_REPO), REPO, already=REPO), "репозиторий обновлений")
edit(J / "ui/settings/SettingsTab.kt", sub_required(
    re.escape(f"https://github.com/{UPSTREAM_REPO}"), f"https://github.com/{REPO}", already=f"github.com/{REPO}"), "кнопка GitHub")
edit(J / "ui/settings/SettingsTab.kt", sub_required(
    r"Форк оригинального проекта amurcanov/proxy-turn-vk-android от разработчика SpaceNeuroX\.",
    f"{NAME} — сборка FS VPN на основе qWDTT (SpaceNeuroX/proxy-turn-vk-android), GPL-3.0.",
    already="сборка FS VPN на основе qWDTT"), "строка «о программе»")

# 6. Значок
icons = FS / "icon"
for d in ("mdpi", "hdpi", "xhdpi", "xxhdpi", "xxxhdpi"):
    for name in ("ic_launcher", "ic_launcher_round", "ic_launcher_foreground"):
        src = icons / f"{name}-{d}.webp"
        if not src.exists():
            problems.append(f"нет значка {src.name} — запусти fs/make_icons.py")
            continue
        shutil.copyfile(src, ROOT / f"app/src/main/res/mipmap-{d}/{name}.webp")
bg = ROOT / "app/src/main/res/drawable/ic_launcher_background.xml"
bg.write_text('<?xml version="1.0" encoding="utf-8"?>\n'
              '<shape xmlns:android="http://schemas.android.com/apk/res/android">\n'
              '    <solid android:color="#000000" />\n</shape>\n')
# монохромный значок (Android 13) из цветного выглядит пятном — убираем строку
edit("app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml",
     lambda t: re.sub(r"\s*<monochrome[^>]*/>", "", t), "monochrome")

# 7. Контроль: в коде не осталось чужих ссылок
left = []
for p in list(J.rglob("*.kt")) + list((ROOT / "app/src/main/res").rglob("*.xml")):
    t = p.read_text(errors="ignore")
    for f in FOREIGN:
        if f in t:
            left.append(f"{p.relative_to(ROOT)}: {f}")
if left:
    problems.append("остались чужие ссылки:\n  " + "\n  ".join(left))

if problems:
    print("fsWDTT apply: ОШИБКИ\n- " + "\n- ".join(problems))
    sys.exit(1)
print("fsWDTT apply: OK")
