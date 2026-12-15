import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README_PATH = ROOT / "README.md"
STATS_JSON = ROOT / "data" / "repo_stats.json"
CONTRIB_JSON = ROOT / "data" / "contributions.json"


def replace_block(text: str, tag: str, body: str) -> str:
    pattern = re.compile(
        rf"(<!--\s*PROFILE:{tag}:START\s*-->).*?(<!--\s*PROFILE:{tag}:END\s*-->)",
        re.DOTALL,
    )
    replacement = f"\\1\n{body.strip()}\n\\2"
    updated, count = pattern.subn(replacement, text, count=1)
    if count == 0:
        raise ValueError(f"Missing PROFILE:{tag} marker in README.md")
    return updated


def build_stats_block(repos: list[dict], contrib: dict) -> str:
    total_stars = sum(int(r.get("stars", 0)) for r in repos)
    total_forks = sum(int(r.get("forks", 0)) for r in repos)
    repo_count = len(repos)
    year_contribs = int(contrib.get("total_contributions", 0))
    curr_streak = int(contrib.get("current_streak", 0))
    longest_streak = int(contrib.get("longest_streak", 0))
    synced = datetime.now(timezone.utc).strftime("%b %d, %Y · %H:%M UTC")

    return f"""<div align="center">

| 📦 Repos | ⭐ Stars | 🍴 Forks | 🔥 Year Contribs | ⚡ Streak | 🏆 Best Streak |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **{repo_count}** | **{total_stars}** | **{total_forks}** | **{year_contribs}** | **{curr_streak}d** | **{longest_streak}d** |

<sub>Auto-synced from GitHub API · {synced}</sub>

</div>"""


def build_top_repos_block(repos: list[dict]) -> str:
    by_name = {r.get("name"): r for r in repos}

    def fmt_stars(name: str) -> str:
        item = by_name.get(name)
        if not item:
            return "—"
        return f"⭐ {item.get('stars', 0)}"

    apps_rows = [
        ("Krypton-Player", "Pure-black AMOLED cinema player (`libmpv`, `Media3`, `TDLib`) · Android, TV, Win, Linux"),
        ("Mochy-Music", "Modern expressive Kotlin audio & music player"),
        ("KDownloader", "Parallel chunk downloader engine with Flow & WorkManager"),
        ("Flare", "Expressive Material alerts & toast queues for Compose + Views"),
        ("Vivx", "Lightweight Kotlin UI DSL on top of Jetpack Compose"),
        ("PDF-Toolkit", "All-in-one offline PDF merge, split, compress & viewer for Android"),
    ]
    bots_rows = [
        ("Telegram-Bot-List", "Curated index of RoxyBasicNeedBot production Telegram bots"),
        ("TXT-TO-VIDEO-LEECH-UPLOADER", "Text-to-video renderer & fast link leecher uploader"),
        ("File-Rename-4GB-Bot-Auto-Rename-Bot", "4GB MTProto auto-renamer with custom thumbnails & metadata"),
        ("Zip-Maker-Bot-Zip-Creater-Bot", "Instant batch archive builder with password & cover options"),
        ("PDF-TOOL-BOT", "Telegram PDF converter, compressor, splitter & book finder"),
        ("Telegram-ID-User-Info-Quick-ID-Bot", "Instant user, chat, DC & account metadata inspector"),
    ]

    lines = [
        "#### 📱 Flagship Apps & Kotlin Libraries",
        "",
        "| Repository | Stack | Focus | Stars |",
        "| :--- | :---: | :--- | :---: |",
    ]
    for name, desc in apps_rows:
        item = by_name.get(name, {})
        lang = item.get("language") or "Kotlin"
        url = item.get("html_url") or f"https://github.com/RoxyBasicNeedBot/{name}"
        lines.append(f"| [**{name}**]({url}) | `{lang}` | {desc} | {fmt_stars(name)} |")

    lines.extend([
        "",
        "#### 🤖 Telegram Automation Fleet",
        "",
        "| Bot Repository | Stack | Capability | Stars |",
        "| :--- | :---: | :--- | :---: |",
    ])
    for name, desc in bots_rows:
        item = by_name.get(name, {})
        lang = item.get("language") or "Python"
        url = item.get("html_url") or f"https://github.com/RoxyBasicNeedBot/{name}"
        lines.append(f"| [**{name}**]({url}) | `{lang}` | {desc} | {fmt_stars(name)} |")

    return "\n".join(lines)


def main() -> None:
    repos = json.loads(STATS_JSON.read_text(encoding="utf-8"))
    contrib = json.loads(CONTRIB_JSON.read_text(encoding="utf-8"))
    readme = README_PATH.read_text(encoding="utf-8")
    readme = replace_block(readme, "STATS", build_stats_block(repos, contrib))
    readme = replace_block(readme, "TOP_REPOS", build_top_repos_block(repos))
    README_PATH.write_text(readme, encoding="utf-8")
    print(f"[ok] Updated {README_PATH} ({len(readme.splitlines())} lines)")


if __name__ == "__main__":
    main()
