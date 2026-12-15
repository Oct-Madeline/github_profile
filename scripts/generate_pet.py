#!/usr/bin/env python3
"""Generate an animated Obsidian-Purple Pixel 极其猫 SVG pet for GitHub Profile."""

from __future__ import annotations

import datetime as dt
import json
import math
import os
import random
import urllib.request
from pathlib import Path
from typing import Any

USERNAME = os.environ.get("GITHUB_USERNAME", "Oct-Madeline")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUTPUT_PATH = Path(__file__).resolve().parent.parent / "assets" / "gemini-pet.svg"

DIALOGUE_POOLS: dict[str, list[str]] = {
    "OVERDRIVE": [
        "显卡风扇为你轰鸣！今天也是极其极其极其高产的一天喵～",
        "长年薄茧猫爪接住指令！连击代码输出拉满中喵✦",
        "哇啊！commit 像紫水晶流星一样砸过来了喵！！",
        "极其猫已进入星芒超频形态，安比今天也超帅的喵⚡",
        "敲键盘的手速快出残影啦！别忘了喝口水休息一下喵♡",
        "紫光终端全功率运转！本喵帮你把 bug 统统咬碎喵～",
        "灵感条彻底爆表！今天写的每一行都在发紫光喵✨",
        "呼噜呼噜全速推进中，安比的开源宇宙又变大啦喵！",
    ],
    "FOCUSED": [
        "猫爪接住指令！正陪安比极其认真地织构紫光代码喵～",
        "星芒雷达已锁定灵感，每一行代码都闪闪发光喵✦",
        "嘘——安比正在心流领域写代码，极其猫安静守候中喵♪",
        "黑曜石终端同步中…今天也要做出超好玩的作品喵！",
        "发现一颗野生灵感碎片！极其猫已帮你叼进脑洞库喵～",
        "专注力 100%！写完这一段就奖励自己一杯奶茶吧喵♡",
        "紫晶能量稳步上升，极其猫已准备好随时支援喵⚡",
        "键盘哒哒响的声音，对极其猫来说是最安心的催眠曲喵♪",
    ],
    "CRUISING": [
        "晃晃尾巴喝口紫晶咖啡，灵感随时极其降临喵♪",
        "偶尔放空也是为了蓄力！极其猫陪你一起发呆喵～",
        "在黑曜石星空下巡航中，随时待命接住新点子喵✦",
        "喵呜～伸个懒腰，今天要折腾什么有趣的小玩具呢？",
        "已开启低功耗呼噜模式，摸摸猫耳就能加速充能喵♡",
        "代码写不完也没关系，开心才是最极其重要的事喵！",
        "悄悄把今天的星光存进黑曜石笔记里啦喵✨",
        "微风拂过猫耳，适合一边听歌一边写点小东西喵♪",
    ],
    "STANDBY": [
        "极其猫能量告急喵…快 push 一个 commit 投喂本喵吧！",
        "呼噜呼噜…在紫晶盒子里打盹等安比回来写代码喵🌙",
        "星芒电池剩余 10%，急需一口新鲜的代码小鱼干喵！",
        "只要一个 commit，极其猫就能原地满血复活给你看喵⚡",
        "悄悄探出猫耳瞄一眼…安比今天准备开工了吗喵？",
        "黑曜石终端待机中，随时准备为你点燃紫色星火喵✦",
        "哪怕只改一行 README，本喵也会极其开心地摇尾巴喵♡",
        "蓄力完毕！等安比一声令下就立刻满血出击喵～",
    ],
}


def fetch_github_stats(username: str, token: str) -> dict[str, Any]:
    """Fetch yearly & 7-day contributions via GraphQL (with REST fallback)."""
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
                "User-Agent": "jiqimao-pet-generator",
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
            print(f"[warn] GraphQL fetch failed, falling back to REST: {exc}")

    try:
        req = urllib.request.Request(
            f"https://api.github.com/users/{username}",
            headers={"User-Agent": "jiqimao-pet-generator"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            u = json.loads(resp.read().decode("utf-8"))
        stats["public_repos"] = int(u.get("public_repos", stats["public_repos"]))
        stats["followers"] = int(u.get("followers", stats["followers"]))
    except Exception as exc:
        print(f"[warn] REST fallback skipped: {exc}")

    return stats


def compute_pet_state(stats: dict[str, Any]) -> dict[str, Any]:
    total = stats["total_contributions"]
    week = stats["week_contributions"]
    streak = stats["streak_days"]
    repos = stats["public_repos"]

    xp_total = total * 12 + repos * 25 + streak * 15
    level = max(1, int(math.floor(math.sqrt(xp_total / 35))) + 1)
    curr_lvl_xp = 35 * ((level - 1) ** 2)
    next_lvl_xp = 35 * (level ** 2)
    span = max(1, next_lvl_xp - curr_lvl_xp)
    xp_in_level = max(0, xp_total - curr_lvl_xp)
    exp_pct = min(100, int(round((xp_in_level / span) * 100)))

    if week >= 15 or streak >= 5:
        mood_code = "OVERDRIVE"
        mood_label = "极其爆肝中 ⚡"
        mood_badge = "#c084fc"
    elif week >= 4 or streak >= 2:
        mood_code = "FOCUSED"
        mood_label = "极其专注中 ✦"
        mood_badge = "#a855f7"
    elif week >= 1:
        mood_code = "CRUISING"
        mood_label = "巡航摸鱼中 ☕"
        mood_badge = "#8b5cf6"
    else:
        mood_code = "STANDBY"
        mood_label = "待机充电中 🌙"
        mood_badge = "#d8b4fe"

    pool = list(DIALOGUE_POOLS[mood_code])
    random.shuffle(pool)
    dialogues = pool[:6]

    return {
        "level": level,
        "xp_total": xp_total,
        "exp_pct": exp_pct,
        "mood_code": mood_code,
        "mood_label": mood_label,
        "mood_badge": mood_badge,
        "dialogues": dialogues,
    }


def render_svg(stats: dict[str, Any], pet: dict[str, Any]) -> str:
    now_str = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=8)).strftime("%Y-%m-%d %H:%M CST")
    bar_fill_w = max(16, int(round(494 * pet["exp_pct"] / 100)))

    quote_nodes = "\n".join(
        f'    <text x="12" y="150" class="cn quote-line q-{idx}" font-size="12" fill="#f3e8ff">'
        f'<tspan class="mono" fill="#c084fc">&gt;_</tspan> {line}'
        f'<tspan class="mono cursor-blink" fill="#a855f7"> _</tspan></text>'
        for idx, line in enumerate(pet["dialogues"])
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="760" height="228" viewBox="0 0 760 228" role="img" aria-label="极其猫 黑曜石紫电子宠物">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0e0c15"/>
      <stop offset="55%" stop-color="#151125"/>
      <stop offset="100%" stop-color="#22173d"/>
    </linearGradient>
    <linearGradient id="purpleBar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#6d28d9"/>
      <stop offset="55%" stop-color="#8b5cf6"/>
      <stop offset="100%" stop-color="#c084fc"/>
    </linearGradient>
    <linearGradient id="starGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#f3e8ff"/>
      <stop offset="50%" stop-color="#c084fc"/>
      <stop offset="100%" stop-color="#8b5cf6"/>
    </linearGradient>
    <pattern id="scanlines" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#a855f7" fill-opacity="0.045"/>
    </pattern>
    <clipPath id="dialogueClip">
      <rect x="6" y="132" width="486" height="28" rx="6"/>
    </clipPath>
    <filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="3.2" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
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

      .quote-line {{ opacity: 0; animation: quoteCycle 30s ease-in-out infinite; }}
      .q-0 {{ animation-delay: -0.6s; }}
      .q-1 {{ animation-delay: 4.4s; }}
      .q-2 {{ animation-delay: 9.4s; }}
      .q-3 {{ animation-delay: 14.4s; }}
      .q-4 {{ animation-delay: 19.4s; }}
      .q-5 {{ animation-delay: 24.4s; }}

      @keyframes quoteCycle {{
        0% {{ opacity: 0; transform: translateY(5px); }}
        2% {{ opacity: 1; transform: translateY(0px); }}
        14.5% {{ opacity: 1; transform: translateY(0px); }}
        16.6% {{ opacity: 0; transform: translateY(-5px); }}
        100% {{ opacity: 0; transform: translateY(5px); }}
      }}
      @keyframes bob {{
        0%, 100% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-4px); }}
      }}
      @keyframes wag {{
        0%, 100% {{ transform: rotate(0deg); }}
        50% {{ transform: rotate(10deg); }}
      }}
      @keyframes tap {{
        0% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-3px); }}
      }}
      @keyframes blinkOpen {{
        0%, 91%, 100% {{ opacity: 1; }}
        94%, 97% {{ opacity: 0; }}
      }}
      @keyframes blinkClosed {{
        0%, 91%, 100% {{ opacity: 0; }}
        94%, 97% {{ opacity: 1; }}
      }}
      @keyframes starFloat {{
        0%, 100% {{ transform: translateY(0px) scale(1); }}
        50% {{ transform: translateY(-5px) scale(1.08); }}
      }}
      @keyframes twinkle {{
        0%, 100% {{ opacity: 0.25; }}
        50% {{ opacity: 1; }}
      }}
      @keyframes pulse {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.35; }}
      }}
      @keyframes cursor {{
        0% {{ opacity: 1; }}
        50% {{ opacity: 0; }}
      }}
    </style>
  </defs>

  <rect x="2" y="2" width="756" height="224" rx="14" fill="url(#bgGrad)" stroke="#3b2f5c" stroke-width="1.6"/>
  <rect x="2" y="2" width="756" height="224" rx="14" fill="url(#scanlines)"/>

  <path d="M 2 16 Q 2 2 16 2 L 744 2 Q 758 2 758 16 L 758 34 L 2 34 Z" fill="#171226" fill-opacity="0.92"/>
  <line x1="2" y1="34" x2="758" y2="34" stroke="#3b2f5c" stroke-width="1"/>
  <circle cx="22" cy="18" r="4.5" fill="#c084fc" class="pulse-dot"/>
  <circle cx="38" cy="18" r="4.5" fill="#8b5cf6" fill-opacity="0.75"/>
  <circle cx="54" cy="18" r="4.5" fill="#3b2f5c"/>
  <text x="72" y="22" class="cn" font-size="12" font-weight="600" fill="#c084fc" letter-spacing="0.6">极其猫 // NEKO_OS v2.0 ✦</text>
  <text x="740" y="22" text-anchor="end" class="mono" font-size="10.5" fill="#8f88a8">SYNCED {now_str}</text>

  <rect x="18" y="48" width="206" height="162" rx="10" fill="#0d0a14" stroke="#3b2f5c" stroke-width="1"/>
  <ellipse cx="121" cy="184" rx="60" ry="10" fill="#8b5cf6" fill-opacity="0.18"/>
  <ellipse cx="121" cy="184" rx="38" ry="5" fill="#c084fc" fill-opacity="0.24"/>

  <rect x="38" y="72" width="5" height="5" fill="#c084fc" class="spark-1"/>
  <rect x="196" y="84" width="5" height="5" fill="#d8b4fe" class="spark-2"/>
  <rect x="46" y="156" width="4" height="4" fill="#8b5cf6" class="spark-3"/>
  <rect x="188" y="150" width="4" height="4" fill="#c084fc" class="spark-1"/>

  <g class="star-float" filter="url(#glow)">
    <path d="M121 53 C122.2 61.5 123.5 62.8 132 64 C123.5 65.2 122.2 66.5 121 75 C119.8 66.5 118.5 65.2 110 64 C118.5 62.8 119.8 61.5 121 53 Z" fill="url(#starGrad)"/>
  </g>

  <g class="cat-bob">
    <g class="tail-wag">
      <rect x="153" y="150" width="16" height="8" fill="#241e38"/>
      <rect x="161" y="134" width="8" height="16" fill="#241e38"/>
      <rect x="161" y="134" width="8" height="8" fill="#a855f7"/>
    </g>

    <rect x="81" y="86" width="16" height="16" fill="#241e38"/>
    <rect x="145" y="86" width="16" height="16" fill="#241e38"/>
    <rect x="89" y="94" width="8" height="8" fill="#8b5cf6"/>
    <rect x="145" y="94" width="8" height="8" fill="#8b5cf6"/>

    <rect x="89" y="94" width="64" height="8" fill="#241e38"/>
    <rect x="81" y="102" width="80" height="40" fill="#241e38"/>
    <rect x="117" y="104" width="8" height="6" fill="#d8b4fe"/>

    <rect x="89" y="142" width="64" height="32" fill="#241e38"/>
    <rect x="105" y="150" width="32" height="24" fill="#f3e8ff"/>

    <rect x="85" y="142" width="72" height="8" fill="#7c3aed"/>
    <rect x="117" y="146" width="8" height="10" fill="#c084fc"/>

    <rect x="89" y="170" width="16" height="10" fill="#f3e8ff" class="paw-tap"/>
    <rect x="137" y="170" width="16" height="10" fill="#f3e8ff"/>

    <rect x="87" y="128" width="8" height="5" fill="#9333ea" fill-opacity="0.8"/>
    <rect x="147" y="128" width="8" height="5" fill="#9333ea" fill-opacity="0.8"/>

    <g class="eyes-open">
      <rect x="97" y="114" width="14" height="14" fill="#f3e8ff"/>
      <rect x="131" y="114" width="14" height="14" fill="#f3e8ff"/>
      <rect x="101" y="118" width="8" height="8" fill="#a855f7"/>
      <rect x="135" y="118" width="8" height="8" fill="#a855f7"/>
      <rect x="101" y="118" width="3" height="3" fill="#ffffff"/>
      <rect x="135" y="118" width="3" height="3" fill="#ffffff"/>
    </g>

    <g class="eyes-closed">
      <rect x="97" y="121" width="14" height="4" fill="#c084fc"/>
      <rect x="131" y="121" width="14" height="4" fill="#c084fc"/>
    </g>

    <rect x="119" y="128" width="4" height="4" fill="#c084fc"/>
  </g>

  <text x="121" y="201" text-anchor="middle" class="cn" font-size="11.5" font-weight="600" fill="#d4d0e6">极其猫 · #{USERNAME}</text>

  <g transform="translate(242, 48)">
    <text x="0" y="18" class="mono" font-size="17" font-weight="700" fill="#f3e8ff">LV.{pet["level"]:02d}</text>
    <text x="64" y="18" class="cn" font-size="13" fill="#a69ec2">星芒猫耳 · 紫晶搭档</text>

    <rect x="364" y="2" width="134" height="22" rx="11" fill="#23183d" stroke="{pet["mood_badge"]}" stroke-width="1"/>
    <circle cx="378" cy="13" r="3.5" fill="{pet["mood_badge"]}" class="pulse-dot"/>
    <text x="388" y="17" class="cn" font-size="11" font-weight="600" fill="#f3e8ff">{pet["mood_label"]}</text>

    <text x="0" y="45" class="cn" font-size="11" fill="#a69ec2">成长经验值 (EXP)</text>
    <text x="498" y="45" text-anchor="end" class="mono" font-size="11" fill="#c084fc">{pet["xp_total"]} XP ({pet["exp_pct"]}%)</text>
    <rect x="0" y="53" width="498" height="10" rx="5" fill="#171226" stroke="#3b2f5c" stroke-width="1"/>
    <rect x="2" y="55" width="{bar_fill_w}" height="6" rx="3" fill="url(#purpleBar)"/>

    <g transform="translate(0, 76)">
      <rect x="0" y="0" width="158" height="44" rx="8" fill="#0d0a14" stroke="#3b2f5c" stroke-width="1"/>
      <text x="12" y="17" class="cn" font-size="10.5" fill="#8f88a8">近一年投喂 (1Y)</text>
      <text x="12" y="36" class="mono" font-size="16" font-weight="700" fill="#c084fc">{stats["total_contributions"]}</text>

      <rect x="170" y="0" width="158" height="44" rx="8" fill="#0d0a14" stroke="#3b2f5c" stroke-width="1"/>
      <text x="182" y="17" class="cn" font-size="10.5" fill="#8f88a8">近 7 天活跃</text>
      <text x="182" y="36" class="mono" font-size="16" font-weight="700" fill="#a855f7">+{stats["week_contributions"]}</text>

      <rect x="340" y="0" width="158" height="44" rx="8" fill="#0d0a14" stroke="#3b2f5c" stroke-width="1"/>
      <text x="352" y="17" class="cn" font-size="10.5" fill="#8f88a8">连续陪伴</text>
      <text x="352" y="36" class="mono" font-size="16" font-weight="700" fill="#d8b4fe">{stats["streak_days"]} DAYS</text>
    </g>

    <rect x="0" y="130" width="498" height="32" rx="8" fill="#0d0a14" stroke="#3b2f5c" stroke-width="1"/>
    <g clip-path="url(#dialogueClip)">
{quote_nodes}
    </g>
  </g>
</svg>
"""


def main() -> None:
    stats = fetch_github_stats(USERNAME, TOKEN)
    pet = compute_pet_state(stats)
    svg = render_svg(stats, pet)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(svg, encoding="utf-8")
    print(f"Generated {OUTPUT_PATH} | LV.{pet['level']} | {pet['mood_code']} | lines={len(pet['dialogues'])}")


if __name__ == "__main__":
    main()
