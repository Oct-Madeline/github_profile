#!/usr/bin/env python3
"""Generate an animated Obsidian-Purple Pixel Pet SVG from pet.config.json."""

from __future__ import annotations

import datetime as dt
import json
import math
import os
import random
import urllib.request
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT_DIR / "pet.config.json"
OUTPUT_PATH = ROOT_DIR / "assets" / "gemini-pet.svg"
USERNAME = os.environ.get("GITHUB_USERNAME", "Oct-Madeline")
TOKEN = os.environ.get("GITHUB_TOKEN", "")


def load_config() -> dict[str, Any]:
    with CONFIG_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def fetch_github_stats(username: str, token: str) -> dict[str, Any]:
    stats: dict[str, Any] = {
        "total_contributions": 21,
        "week_contributions": 19,
        "streak_days": 1,
        "public_repos": 6,
        "followers": 1,
    }
    if token:
        query = """
        query($login: String!) {
          user(login: $login) {
            followers { totalCount }
            repositories(privacy: PUBLIC) { totalCount }
            contributionsCollection {
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays {
                    contributionCount
                    date
                  }
                }
              }
            }
          }
        }
        """
        payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=payload,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": "github-profile-pet-generator",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            user = data.get("data", {}).get("user")
            if user:
                cal = user["contributionsCollection"]["contributionCalendar"]
                days = [d for w in cal["weeks"] for d in w["contributionDays"]]
                recent_7 = days[-7:] if len(days) >= 7 else days
                week_sum = sum(d["contributionCount"] for d in recent_7)
                streak = 0
                for idx, d in enumerate(reversed(days)):
                    if d["contributionCount"] > 0:
                        streak += 1
                    elif idx == 0:
                        continue
                    else:
                        break
                stats["total_contributions"] = int(cal["totalContributions"])
                stats["week_contributions"] = int(week_sum)
                stats["streak_days"] = int(streak)
                stats["public_repos"] = int(user["repositories"]["totalCount"])
                stats["followers"] = int(user["followers"]["totalCount"])
                return stats
        except Exception as exc:
            print(f"[warn] GraphQL fetch failed: {exc}")
    try:
        req = urllib.request.Request(
            f"https://api.github.com/users/{username}",
            headers={"User-Agent": "github-profile-pet-generator"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            u = json.loads(resp.read().decode("utf-8"))
        stats["public_repos"] = int(u.get("public_repos", stats["public_repos"]))
        stats["followers"] = int(u.get("followers", stats["followers"]))
    except Exception as exc:
        print(f"[warn] REST fallback skipped: {exc}")
    return stats


def compute_pet_state(stats: dict[str, Any], cfg: dict[str, Any]) -> dict[str, Any]:
    total = stats["total_contributions"]
    week = stats["week_contributions"]
    streak = stats["streak_days"]
    repos = stats["public_repos"]
    xp_total = total * 12 + repos * 25 + streak * 15
    level = max(1, int(math.floor(math.sqrt(xp_total / 35))) + 1)
    curr_lvl_xp = 35 * ((level - 1) ** 2)
    next_lvl_xp = 35 * (level ** 2)
    span = max(1, next_lvl_xp - curr_lvl_xp)
    exp_pct = min(100, int(round((max(0, xp_total - curr_lvl_xp) / span) * 100)))
    if week >= 15 or streak >= 5:
        mood_code = "OVERDRIVE"
    elif week >= 4 or streak >= 2:
        mood_code = "FOCUSED"
    elif week >= 1:
        mood_code = "CRUISING"
    else:
        mood_code = "STANDBY"
    mood_cfg = cfg["moods"][mood_code]
    owner = cfg.get("owner_nickname", USERNAME)
    pool = [line.replace("{owner}", owner) for line in mood_cfg["dialogues"]]
    random.shuffle(pool)
    count = max(1, min(len(pool), int(cfg.get("lines_per_cycle", 6))))
    return {
        "level": level,
        "xp_total": xp_total,
        "exp_pct": exp_pct,
        "mood_code": mood_code,
        "mood_label": mood_cfg["label"],
        "mood_badge": mood_cfg["badge_color"],
        "dialogues": pool[:count],
    }


def render_svg(stats: dict[str, Any], pet: dict[str, Any], cfg: dict[str, Any]) -> str:
    t = cfg["theme"]
    tz_offset = int(cfg.get("timezone_offset_hours", 8))
    tz_label = cfg.get("timezone_label", "CST")
    now_str = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=tz_offset)).strftime(f"%Y-%m-%d %H:%M {tz_label}")
    bar_fill_w = max(16, int(round(494 * pet["exp_pct"] / 100)))
    n_lines = len(pet["dialogues"])
    sec_per_line = max(3, int(cfg.get("rotate_seconds_per_line", 5)))
    total_dur = n_lines * sec_per_line
    slot_pct = 100.0 / n_lines
    fade_in = round(slot_pct * 0.12, 2)
    hold_end = round(slot_pct * 0.87, 2)
    fade_out = round(slot_pct, 2)
    delay_rules = "\n".join(
        f"      .q-{i} {{ animation-delay: {(-0.6 if i == 0 else i * sec_per_line - 0.6):.1f}s; }}"
        for i in range(n_lines)
    )
    quote_nodes = "\n".join(
        f'    <text x="12" y="150" class="cn quote-line q-{idx}" font-size="12" fill="{t["text_main"]}">'
        f'<tspan class="mono" fill="{t["accent"]}">&gt;_</tspan> {line}'
        f'<tspan class="mono cursor-blink" fill="{t["primary"]}"> _</tspan></text>'
        for idx, line in enumerate(pet["dialogues"])
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="760" height="228" viewBox="0 0 760 228" role="img" aria-label="{cfg["pet_name"]} 电子宠物">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t["bg_start"]}"/>
      <stop offset="55%" stop-color="{t["bg_mid"]}"/>
      <stop offset="100%" stop-color="{t["bg_end"]}"/>
    </linearGradient>
    <linearGradient id="purpleBar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["deep"]}"/>
      <stop offset="55%" stop-color="{t["primary"]}"/>
      <stop offset="100%" stop-color="{t["accent"]}"/>
    </linearGradient>
    <linearGradient id="starGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t["text_main"]}"/>
      <stop offset="50%" stop-color="{t["accent"]}"/>
      <stop offset="100%" stop-color="{t["primary"]}"/>
    </linearGradient>
    <pattern id="scanlines" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="{t["primary"]}" fill-opacity="0.045"/>
    </pattern>
    <clipPath id="dialogueClip">
      <rect x="6" y="132" width="486" height="28" rx="6"/>
    </clipPath>
    <filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="3.2" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <style>
      .mono {{ font-family: 'Fira Code', 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
      .cn {{ font-family: 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', 'Noto Sans CJK SC', 'Segoe UI', sans-serif; }}
      .cat-bob {{ animation: bob 2.6s ease-in-out infinite; transform-origin: 120px 140px; }}
      .tail-wag {{ animation: wag 1.8s ease-in-out infinite; transform-origin: 162px 158px; }}
      .paw-tap {{ animation: tap 0.9s steps(2, end) infinite; }}
      .eyes-open {{ animation: blinkOpen 4.2s infinite; }}
      .eyes-closed {{ animation: blinkClosed 4.2s infinite; }}
      .star-float {{ animation: starFloat 2.8s ease-in-out infinite; transform-origin: 120px 58px; }}
      .spark-1 {{ animation: twinkle 2.2s ease-in-out infinite; }}
      .spark-2 {{ animation: twinkle 2.8s ease-in-out 0.7s infinite; }}
      .spark-3 {{ animation: twinkle 2.4s ease-in-out 1.3s infinite; }}
      .pulse-dot {{ animation: pulse 1.8s ease-in-out infinite; }}
      .cursor-blink {{ animation: cursor 1.1s steps(2, end) infinite; }}
      .quote-line {{ opacity: 0; animation: quoteCycle {total_dur}s ease-in-out infinite; }}
{delay_rules}
      @keyframes quoteCycle {{
        0% {{ opacity: 0; transform: translateY(5px); }}
        {fade_in}% {{ opacity: 1; transform: translateY(0px); }}
        {hold_end}% {{ opacity: 1; transform: translateY(0px); }}
        {fade_out}% {{ opacity: 0; transform: translateY(-5px); }}
        100% {{ opacity: 0; transform: translateY(5px); }}
      }}
      @keyframes bob {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-4px); }} }}
      @keyframes wag {{ 0%, 100% {{ transform: rotate(0deg); }} 50% {{ transform: rotate(10deg); }} }}
      @keyframes tap {{ 0% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-3px); }} }}
      @keyframes blinkOpen {{ 0%, 91%, 100% {{ opacity: 1; }} 94%, 97% {{ opacity: 0; }} }}
      @keyframes blinkClosed {{ 0%, 91%, 100% {{ opacity: 0; }} 94%, 97% {{ opacity: 1; }} }}
      @keyframes starFloat {{ 0%, 100% {{ transform: translateY(0px) scale(1); }} 50% {{ transform: translateY(-5px) scale(1.08); }} }}
      @keyframes twinkle {{ 0%, 100% {{ opacity: 0.25; }} 50% {{ opacity: 1; }} }}
      @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
      @keyframes cursor {{ 0% {{ opacity: 1; }} 50% {{ opacity: 0; }} }}
    </style>
  </defs>
  <rect x="2" y="2" width="756" height="224" rx="14" fill="url(#bgGrad)" stroke="{t["border"]}" stroke-width="1.6"/>
  <rect x="2" y="2" width="756" height="224" rx="14" fill="url(#scanlines)"/>
  <path d="M 2 16 Q 2 2 16 2 L 744 2 Q 758 2 758 16 L 758 34 L 2 34 Z" fill="{t["topbar_bg"]}" fill-opacity="0.92"/>
  <line x1="2" y1="34" x2="758" y2="34" stroke="{t["border"]}" stroke-width="1"/>
  <circle cx="22" cy="18" r="4.5" fill="{t["accent"]}" class="pulse-dot"/>
  <circle cx="38" cy="18" r="4.5" fill="{t["primary"]}" fill-opacity="0.75"/>
  <circle cx="54" cy="18" r="4.5" fill="{t["border"]}"/>
  <text x="72" y="22" class="cn" font-size="12" font-weight="600" fill="{t["accent"]}" letter-spacing="0.6">{cfg["os_title"]}</text>
  <text x="740" y="22" text-anchor="end" class="mono" font-size="10.5" fill="{t["text_dim"]}">SYNCED {now_str}</text>
  <rect x="18" y="48" width="206" height="162" rx="10" fill="{t["panel_bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <ellipse cx="121" cy="184" rx="60" ry="10" fill="{t["primary"]}" fill-opacity="0.18"/>
  <ellipse cx="121" cy="184" rx="38" ry="5" fill="{t["accent"]}" fill-opacity="0.24"/>
  <rect x="38" y="72" width="5" height="5" fill="{t["accent"]}" class="spark-1"/>
  <rect x="196" y="84" width="5" height="5" fill="{t["highlight"]}" class="spark-2"/>
  <rect x="46" y="156" width="4" height="4" fill="{t["primary"]}" class="spark-3"/>
  <rect x="188" y="150" width="4" height="4" fill="{t["accent"]}" class="spark-1"/>
  <g class="star-float" filter="url(#glow)">
    <path d="M121 53 C122.2 61.5 123.5 62.8 132 64 C123.5 65.2 122.2 66.5 121 75 C119.8 66.5 118.5 65.2 110 64 C118.5 62.8 119.8 61.5 121 53 Z" fill="url(#starGrad)"/>
  </g>
  <g class="cat-bob">
    <g class="tail-wag">
      <rect x="153" y="150" width="16" height="8" fill="#241e38"/>
      <rect x="161" y="134" width="8" height="16" fill="#241e38"/>
      <rect x="161" y="134" width="8" height="8" fill="{t["primary"]}"/>
    </g>
    <rect x="81" y="86" width="16" height="16" fill="#241e38"/>
    <rect x="145" y="86" width="16" height="16" fill="#241e38"/>
    <rect x="89" y="94" width="8" height="8" fill="{t["primary"]}"/>
    <rect x="145" y="94" width="8" height="8" fill="{t["primary"]}"/>
    <rect x="89" y="94" width="64" height="8" fill="#241e38"/>
    <rect x="81" y="102" width="80" height="40" fill="#241e38"/>
    <rect x="117" y="104" width="8" height="6" fill="{t["highlight"]}"/>
    <rect x="89" y="142" width="64" height="32" fill="#241e38"/>
    <rect x="105" y="150" width="32" height="24" fill="{t["text_main"]}"/>
    <rect x="85" y="142" width="72" height="8" fill="{t["deep"]}"/>
    <rect x="117" y="146" width="8" height="10" fill="{t["accent"]}"/>
    <rect x="89" y="170" width="16" height="10" fill="{t["text_main"]}" class="paw-tap"/>
    <rect x="137" y="170" width="16" height="10" fill="{t["text_main"]}"/>
    <rect x="87" y="128" width="8" height="5" fill="{t["deep"]}" fill-opacity="0.85"/>
    <rect x="147" y="128" width="8" height="5" fill="{t["deep"]}" fill-opacity="0.85"/>
    <g class="eyes-open">
      <rect x="97" y="114" width="14" height="14" fill="{t["text_main"]}"/>
      <rect x="131" y="114" width="14" height="14" fill="{t["text_main"]}"/>
      <rect x="101" y="118" width="8" height="8" fill="{t["primary"]}"/>
      <rect x="135" y="118" width="8" height="8" fill="{t["primary"]}"/>
      <rect x="101" y="118" width="3" height="3" fill="#ffffff"/>
      <rect x="135" y="118" width="3" height="3" fill="#ffffff"/>
    </g>
    <g class="eyes-closed">
      <rect x="97" y="121" width="14" height="4" fill="{t["accent"]}"/>
      <rect x="131" y="121" width="14" height="4" fill="{t["accent"]}"/>
    </g>
    <rect x="119" y="128" width="4" height="4" fill="{t["accent"]}"/>
  </g>
  <text x="121" y="201" text-anchor="middle" class="cn" font-size="11.5" font-weight="600" fill="#d4d0e6">{cfg["pet_name"]} · #{USERNAME}</text>
  <g transform="translate(242, 48)">
    <text x="0" y="18" class="mono" font-size="17" font-weight="700" fill="{t["text_main"]}">LV.{pet["level"]:02d}</text>
    <text x="64" y="18" class="cn" font-size="13" fill="{t["text_muted"]}">{cfg["companion_subtitle"]}</text>
    <rect x="364" y="2" width="134" height="22" rx="11" fill="#23183d" stroke="{pet["mood_badge"]}" stroke-width="1"/>
    <circle cx="378" cy="13" r="3.5" fill="{pet["mood_badge"]}" class="pulse-dot"/>
    <text x="388" y="17" class="cn" font-size="11" font-weight="600" fill="{t["text_main"]}">{pet["mood_label"]}</text>
    <text x="0" y="45" class="cn" font-size="11" fill="{t["text_muted"]}">成长经验值 (EXP)</text>
    <text x="498" y="45" text-anchor="end" class="mono" font-size="11" fill="{t["accent"]}">{pet["xp_total"]} XP ({pet["exp_pct"]}%)</text>
    <rect x="0" y="53" width="498" height="10" rx="5" fill="{t["topbar_bg"]}" stroke="{t["border"]}" stroke-width="1"/>
    <rect x="2" y="55" width="{bar_fill_w}" height="6" rx="3" fill="url(#purpleBar)"/>
    <g transform="translate(0, 76)">
      <rect x="0" y="0" width="158" height="44" rx="8" fill="{t["panel_bg"]}" stroke="{t["border"]}" stroke-width="1"/>
      <text x="12" y="17" class="cn" font-size="10.5" fill="{t["text_dim"]}">近一年投喂 (1Y)</text>
      <text x="12" y="36" class="mono" font-size="16" font-weight="700" fill="{t["accent"]}">{stats["total_contributions"]}</text>
      <rect x="170" y="0" width="158" height="44" rx="8" fill="{t["panel_bg"]}" stroke="{t["border"]}" stroke-width="1"/>
      <text x="182" y="17" class="cn" font-size="10.5" fill="{t["text_dim"]}">近 7 天活跃</text>
      <text x="182" y="36" class="mono" font-size="16" font-weight="700" fill="{t["primary"]}">+{stats["week_contributions"]}</text>
      <rect x="340" y="0" width="158" height="44" rx="8" fill="{t["panel_bg"]}" stroke="{t["border"]}" stroke-width="1"/>
      <text x="352" y="17" class="cn" font-size="10.5" fill="{t["text_dim"]}">连续陪伴</text>
      <text x="352" y="36" class="mono" font-size="16" font-weight="700" fill="{t["highlight"]}">{stats["streak_days"]} DAYS</text>
    </g>
    <rect x="0" y="130" width="498" height="32" rx="8" fill="{t["panel_bg"]}" stroke="{t["border"]}" stroke-width="1"/>
    <g clip-path="url(#dialogueClip)">
{quote_nodes}
    </g>
  </g>
</svg>
"""


def main() -> None:
    cfg = load_config()
    stats = fetch_github_stats(USERNAME, TOKEN)
    pet = compute_pet_state(stats, cfg)
    svg = render_svg(stats, pet, cfg)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(svg, encoding="utf-8")
    print(f"Generated {OUTPUT_PATH} | {cfg['pet_name']} LV.{pet['level']} | {pet['mood_code']} | lines={len(pet['dialogues'])}")


if __name__ == "__main__":
    main()
