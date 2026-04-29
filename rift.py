#!/usr/bin/env python3
"""
星穹漂流者 v3.5 · 无错误稳定版
裂隙空域 · 永久回声 · 共鸣深度成长 · 世界事件
环形无限空域 / 留言永久存档 / 宇宙信号+漂流者双回响
"""

import math
import random
import time
import sys
import os
import json
import argparse
from collections import deque

# ============================
# 基础配置与参数
# ============================
parser = argparse.ArgumentParser(description="星穹漂流者｜无限环形空域 · 裂隙回响")
parser.add_argument("--width", type=int, default=90)
parser.add_argument("--height", type=int, default=40)
parser.add_argument("--density", type=float, default=0.028)
parser.add_argument("--speed", type=float, default=0.065)
parser.add_argument("--signal-prob", type=float, default=0.0025)
parser.add_argument("--save-file", type=str, default=".echo_archive.json")
parser.add_argument("--player-save", type=str, default=".player_progress.json")
args = parser.parse_args()

WIDTH = args.width
HEIGHT = args.height
STAR_DENSITY = args.density
FLOW_SPEED = args.speed
SIGNAL_PROB = args.signal_prob
SAVE_FILE = args.save_file
PLAYER_SAVE = args.player_save

# ============================
# 宇宙讯息库
# ============================
COSMIC_MESSAGES = [
    "……我们曾在这里……",
    "请继续航行。不要回头。",
    "你听到的，是跨越岁月的虚空残响。",
    "这片空白空域，收容所有独行的意识。",
    "裂缝是我们的栖所，静默是永恒的盟约。",
    "你并不孤单，无数微光与你同流。",
    "信号穿越荒芜，只为抵达同频之人眼底。",
    "停驻在无人之地，方能听见深层共振。",
    "星流循环往复，行者印记永不消亡。",
    "黑暗只是未被微光触碰的寂静。",
]

RARE_COSMIC_MESSAGES = [
    "……我们曾在这里……",
    "你听到的，是跨越岁月的虚空残响。",
    "停驻在无人之地，方能听见深层共振。",
]

ORIGIN_ECHO = "无人航道为栖，裂隙暗流为盟。微光从不喧哗，同频自会相逢。"

# ============================
# 共鸣里程碑
# ============================
RESONANCE_MILESTONES = [
    (0,    "初入星穹",     "◈", "刚刚睁眼的独行者，感知尚未展开。"),
    (50,   "微光感知",     "◈", "开始能感受到星穹中不属于自己的震颤。"),
    (120,  "裂隙常客",     "◆", "你已熟悉裂隙的呼吸，信号在你周围汇聚。"),
    (250,  "回声收集者",   "◇", "无数同路人的印记在你意识中留下刻痕。"),
    (400,  "深空守望者",   "✦", "你的存在本身已成为其他行者的灯塔。"),
    (600,  "共鸣织网者",   "✧", "你走过的轨迹，正在编织一张看不见的连接之网。"),
    (900,  "裂隙行者",     "◈", "你已不再是独行者——你是裂隙本身的一部分。"),
]

def get_current_milestone(player):
    depth = player.get("resonance_depth", 0)
    current = RESONANCE_MILESTONES[0]
    for ms in RESONANCE_MILESTONES:
        if depth >= ms[0]:
            current = ms
    return current

def check_milestone(player, previous_depth):
    for ms in RESONANCE_MILESTONES:
        if previous_depth < ms[0] <= player.get("resonance_depth", 0):
            if ms[0] not in player.get("milestones", []):
                player["milestones"].append(ms[0])
                return True, ms
    return False, None

# ============================
# 世界事件
# ============================
EVENT_CONSCIOUSNESS_RESONANCE = "consciousness_resonance"
EVENT_DEEP_SURGE = "deep_surge"
EVENT_RIFT_BLOOM = "rift_bloom"
EVENT_SILENT_EPOCH = "silent_epoch"
EVENT_STAR_RAIN = "star_rain"
EVENT_VOID_TIDE = "void_tide"

active_events = []
EVENT_CHECK_INTERVAL = 600
event_cooldown = 0
EVENT_COOLDOWN_FRAMES = 1800
echo_threshold_events_triggered = set()
ECHO_COUNT_THRESHOLDS = [30, 60, 100, 180]

def get_event_definition(event_type):
    events = {
        EVENT_CONSCIOUSNESS_RESONANCE: {
            "name": "意识共振",
            "announcement": "…万千支流在这一刻同息…",
            "duration_range": (180, 420),
            "effects": {"reactivate_echoes": True, "signal_boost": 5.0, "range_boost": 1.8},
        },
        EVENT_DEEP_SURGE: {
            "name": "深空暗涌",
            "announcement": "…深空暗涌掠过…群星共舞…",
            "duration_range": (80, 200),
            "effects": {"unified_drift": True, "trail_double": True, "rare_echo_spawn": True},
        },
        EVENT_RIFT_BLOOM: {
            "name": "裂隙绽放",
            "announcement": "…法则的裂缝同时绽放…",
            "duration_range": (120, 300),
            "effects": {"rift_expand": 2.0, "signal_explosion": True},
        },
        EVENT_SILENT_EPOCH: {
            "name": "静默纪元",
            "announcement": "…静默降临…深层回响浮现…",
            "duration_range": (200, 500),
            "effects": {"signal_suppress": 0.15, "rare_only_signals": True, "range_boost": 2.5},
        },
        EVENT_STAR_RAIN: {
            "name": "星雨纪元",
            "announcement": "…星穹撕裂，光点如瀑…",
            "duration_range": (60, 180),
            "effects": {"star_rain": True, "signal_explosion": True},
        },
        EVENT_VOID_TIDE: {
            "name": "虚空潮汐",
            "announcement": "…虚空脉动，裂隙呼吸…",
            "duration_range": (300, 600),
            "effects": {"rift_tidal": True, "tidal_period": 100},
        },
    }
    return events.get(event_type, events[EVENT_CONSCIOUSNESS_RESONANCE])

# ============================
# 裂隙系统
# ============================
rifts = []
RIFT_SPAWN_INTERVAL = 380
RIFT_MAX_COUNT = 5
last_rift_spawn_frame = -200

def spawn_rift(stars):
    if len(rifts) >= RIFT_MAX_COUNT:
        return
    candidates = []
    for s in stars:
        too_close = False
        for r in rifts:
            if math.hypot(s["x"] - r["x"], s["y"] - r["y"]) < 18:
                too_close = True
                break
        if not too_close:
            candidates.append(s)
    if not candidates:
        return
    anchor = random.choice(candidates)
    rifts.append({
        "x": anchor["x"],
        "y": anchor["y"],
        "intensity": random.uniform(0.6, 1.4),
        "base_intensity": random.uniform(0.6, 1.4),
        "life": random.randint(280, 580),
        "phase": random.random() * math.pi * 2,
    })

def update_rifts():
    global rifts
    surviving = []
    current_time = time.time()
    for r in rifts:
        r["life"] -= 1
        if r["life"] > 0:
            for event in active_events:
                if event["effects"].get("rift_tidal"):
                    elapsed = (current_time * 1000) % event["effects"]["tidal_period"]
                    tidal_factor = math.sin(elapsed * 2 * math.pi / event["effects"]["tidal_period"])
                    r["intensity"] = r["base_intensity"] * (1 + 0.5 * tidal_factor)
            surviving.append(r)
    rifts = surviving

def is_player_in_rift(player):
    for r in rifts:
        if math.hypot(player["x"] - r["x"], player["y"] - r["y"]) < 7.0 * r["intensity"]:
            return True
    return False

def get_current_signal_range(player):
    base_range = 6.5 + (player.get("resonance_depth", 0) // 100) * 0.6
    for r in rifts:
        dist = math.hypot(player["x"] - r["x"], player["y"] - r["y"])
        if dist < 7.0 * r["intensity"]:
            base_range *= 1 + 0.45 * (1 - dist / (7.0 * r["intensity"]))
            break
    for event in active_events:
        if event["effects"].get("range_boost"):
            base_range *= event["effects"]["range_boost"]
    return base_range

# ============================
# 事件逻辑
# ============================
def check_world_events(frame, player, signals, echo_archive_count):
    global event_cooldown
    if event_cooldown > 0:
        event_cooldown -= 1
        return None, None
    if frame < 100:
        return None, None

    for threshold in ECHO_COUNT_THRESHOLDS:
        if echo_archive_count >= threshold and threshold not in echo_threshold_events_triggered:
            echo_threshold_events_triggered.add(threshold)
            event_cooldown = EVENT_COOLDOWN_FRAMES
            return EVENT_CONSCIOUSNESS_RESONANCE, get_event_definition(EVENT_CONSCIOUSNESS_RESONANCE)

    player_depth = player.get("resonance_depth", 0)
    base_chance = 0.08
    if player_depth > 300:
        base_chance = 0.12
    if player_depth > 600:
        base_chance = 0.16

    if random.random() < base_chance:
        pool = [
            (EVENT_CONSCIOUSNESS_RESONANCE, 0.2),
            (EVENT_DEEP_SURGE, 0.25),
            (EVENT_RIFT_BLOOM, 0.2 if len(rifts) >= 2 else 0.1),
            (EVENT_SILENT_EPOCH, 0.15 if len(signals) < 8 else 0.05),
            (EVENT_STAR_RAIN, 0.15),
            (EVENT_VOID_TIDE, 0.2 if len(rifts) >= 1 else 0.1),
        ]
        total = sum(w for _, w in pool)
        roll = random.random() * total
        cumulative = 0
        selected = EVENT_DEEP_SURGE
        for typ, weight in pool:
            cumulative += weight
            if roll <= cumulative:
                selected = typ
                break
        event_cooldown = EVENT_COOLDOWN_FRAMES
        return selected, get_event_definition(selected)
    return None, None

def apply_event_effects(event_type, event_def, signals, stars, player, frame):
    effects = event_def["effects"]
    event_data = {
        "type": event_type,
        "start_frame": frame,
        "duration": random.randint(*event_def["duration_range"]),
        "effects": effects,
    }
    active_events.append(event_data)
    if effects.get("reactivate_echoes"):
        for s in signals:
            if s["read"]:
                s["read"] = False
    if effects.get("rift_expand"):
        for r in rifts:
            r["original_intensity"] = r["intensity"]
            r["intensity"] *= effects["rift_expand"]
    if effects.get("unified_drift"):
        surge_angle = random.random() * math.pi * 2
        event_data["surge_angle"] = surge_angle
        for s in stars:
            s["_original_drift_x"] = s["drift_x"]
            s["_original_drift_y"] = s["drift_y"]
    if effects.get("star_rain"):
        for s in stars:
            s["_original_drift_x"] = s["drift_x"]
            s["_original_drift_y"] = s["drift_y"]
            s["drift_x"] *= 3
            s["drift_y"] *= 3
    return event_data

def update_active_events(frame, signals, stars):
    global active_events
    surviving = []
    for event in active_events:
        elapsed = frame - event["start_frame"]
        if elapsed > event["duration"]:
            if event["effects"].get("rift_expand"):
                for r in rifts:
                    if "original_intensity" in r:
                        r["intensity"] = r["original_intensity"]
            if event["effects"].get("unified_drift") or event["effects"].get("star_rain"):
                for s in stars:
                    if "_original_drift_x" in s:
                        s["drift_x"] = s["_original_drift_x"]
                        s["drift_y"] = s["_original_drift_y"]
            continue
        surviving.append(event)
    active_events = surviving

# ============================
# 存档系统
# ============================
def safe_json_save(data, filename):
    try:
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except:
        return False

def safe_json_load(filename, default=None):
    if not os.path.exists(filename):
        return default
    try:
        with open(filename, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return default

def load_echoes():
    data = safe_json_load(SAVE_FILE, [])
    return [e for e in data if e.get("life", 0) > 0]

def save_echoes(signals):
    keep = []
    for s in signals:
        if s.get("from_player"):
            keep.append({
                "x": round(s["x"], 2),
                "y": round(s["y"], 2),
                "life": s["life"],
                "message": s["message"],
            })
    safe_json_save(keep, SAVE_FILE)

def save_player_progress(player):
    data = {
        "resonance_depth": player.get("resonance_depth", 0),
        "echoes_touched": player.get("echoes_touched", 0),
        "cosmic_touched": player.get("cosmic_touched", 0),
        "x": round(player["x"], 2),
        "y": round(player["y"], 2),
    }
    safe_json_save(data, PLAYER_SAVE)

def load_player_progress():
    return safe_json_load(PLAYER_SAVE, {})

# ============================
# 实体生成
# ============================
def create_stars():
    return [
        {
            "x": random.random() * WIDTH,
            "y": random.random() * HEIGHT,
            "brightness": random.random(),
            "drift_x": (random.random() - 0.5) * 0.08,
            "drift_y": (random.random() - 0.5) * 0.04
        }
        for _ in range(int(WIDTH * HEIGHT * STAR_DENSITY))
    ]

def create_player():
    saved = load_player_progress()
    player = {
        "x": WIDTH / 2,
        "y": HEIGHT / 2,
        "char": "◈",
        "trail": deque(maxlen=90),
        "resonance_depth": 0,
        "echoes_touched": 0,
        "cosmic_touched": 0,
        "milestones": [],
    }
    if saved:
        player["resonance_depth"] = saved.get("resonance_depth", 0)
        player["echoes_touched"] = saved.get("echoes_touched", 0)
        player["cosmic_touched"] = saved.get("cosmic_touched", 0)
        player["x"] = saved.get("x", WIDTH / 2)
        player["y"] = saved.get("y", HEIGHT / 2)
        player["char"] = get_current_milestone(player)[2]
    return player

def create_base_signals(stars):
    sigs = []
    for s in random.sample(stars, min(8, len(stars))):
        sigs.append({
            "x": s["x"], "y": s["y"],
            "life": random.randint(45, 110),
            "is_pulsar": random.random() < 0.22,
            "message": random.choice(COSMIC_MESSAGES),
            "read": False,
            "from_player": False,
        })
    return sigs

# ============================
# 渲染引擎
# ============================
def star_char(brightness):
    if brightness > 0.8:
        return "*"
    elif brightness > 0.5:
        return "+"
    return "·"

def render(stars, signals, player, rifts, frame):
    canvas = [[" " for _ in range(WIDTH)] for _ in range(HEIGHT)]
    # 星辰
    for s in stars:
        x, y = int(s["x"]) % WIDTH, int(s["y"]) % HEIGHT
        canvas[y][x] = star_char(s["brightness"])
    # 裂隙
    for r in rifts:
        breath = (math.sin(frame * 0.04 + r["phase"]) + 1) / 2
        rad = 7 * r["intensity"]
        for dy in range(-int(rad), int(rad) + 1):
            for dx in range(-int(rad), int(rad) + 1):
                if math.hypot(dx, dy) < rad and random.random() < 0.06 * breath:
                    rx = (int(r["x"]) + dx) % WIDTH
                    ry = (int(r["y"]) + dy) % HEIGHT
                    canvas[ry][rx] = "·"
    # 信号
    for s in signals:
        x, y = int(s["x"]) % WIDTH, int(s["y"]) % HEIGHT
        if s["from_player"]:
            canvas[y][x] = "⊙"
        elif s["is_pulsar"]:
            canvas[y][x] = "✦"
        else:
            canvas[y][x] = "◉"
    # 轨迹
    for tx, ty in list(player["trail"])[-35:]:
        canvas[int(ty) % HEIGHT][int(tx) % WIDTH] = "˙"
    # 玩家
    px, py = int(player["x"]) % WIDTH, int(player["y"]) % HEIGHT
    canvas[py][px] = player["char"]
    return "\n".join("".join(row) for row in canvas)

# ============================
# 更新逻辑
# ============================
def update_stars(stars):
    for s in stars:
        s["x"] = (s["x"] + s["drift_x"] * FLOW_SPEED) % WIDTH
        s["y"] = (s["y"] + s["drift_y"] * FLOW_SPEED) % HEIGHT
        s["brightness"] = max(0.08, min(1.0, s["brightness"] + (random.random() - 0.5) * 0.025))

def update_signals(signals, stars, player):
    signals[:] = [s for s in signals if s["life"] > 0][:500]
    for s in signals:
        s["life"] -= 0.28
    if random.random() < SIGNAL_PROB and len(signals) < 500:
        s = random.choice(stars)
        signals.append({
            "x": s["x"], "y": s["y"],
            "life": random.randint(35, 95),
            "is_pulsar": random.random() < 0.22,
            "message": random.choice(COSMIC_MESSAGES),
            "read": False,
            "from_player": False,
        })

def cast_echo(player, signals, text):
    if len(signals) >= 500:
        return False
    signals.append({
        "x": player["x"],
        "y": player["y"],
        "life": random.randint(120, 220),
        "from_player": True,
        "message": text.strip() or "一位独行行者，在此空域留下印记。",
        "read": False,
    })
    return True

def scan_message(player, signals):
    rng = get_current_signal_range(player)
    for s in signals:
        if s["read"]:
            continue
        if math.hypot(player["x"] - s["x"], player["y"] - s["y"]) < rng:
            s["read"] = True
            gain = 5 if s["from_player"] else 2
            if is_player_in_rift(player):
                gain = int(gain * 1.5)
            prev = player["resonance_depth"]
            player["resonance_depth"] += gain
            if s["from_player"]:
                player["echoes_touched"] += 1
            else:
                player["cosmic_touched"] += 1
            crossed, milestone = check_milestone(player, prev)
            tip = f"\n共鸣突破：{milestone[1]}" if crossed else ""
            return s["message"], tip
    return "", ""

# ============================
# 跨平台输入
# ============================
try:
    import msvcrt
    HAS_WIN = True
except ImportError:
    HAS_WIN = False

def get_key():
    if HAS_WIN:
        if msvcrt.kbhit():
            return msvcrt.getch().decode("utf-8", errors="ignore").lower()
    else:
        import select
        if select.select([sys.stdin], [], [], 0)[0]:
            return sys.stdin.read(1).lower()
    return None

def input_echo_text():
    print("\n" + " " * 20 + "写下你留在星穹的回声：")
    print(" " * 20 + "➤ ", end="")
    return input().strip()

# ============================
# 主程序
# ============================
def clear_screen():
    os.system("cls" if HAS_WIN else "clear")

def hide_cursor():
    if HAS_WIN:
        print("\033[?25l", end="")

def show_cursor():
    if HAS_WIN:
        print("\033[?25h", end="")

def main():
    global last_rift_spawn_frame
    hide_cursor()
    clear_screen()
    stars = create_stars()
    signals = create_base_signals(stars)
    player = create_player()
    old_echoes = load_echoes()
    signals.extend(old_echoes)
    if not old_echoes:
        cast_echo(player, signals, ORIGIN_ECHO)
        save_echoes(signals)
    frame = 0
    help_show = False
    milestone = get_current_milestone(player)
    player["current_msg"] = f"欢迎回来，{milestone[1]}。星穹依旧在等待你的足迹。"
    try:
        while True:
            key = get_key()
            mx, my = 0, 0
            if key:
                if key == "w": my = -0.5
                elif key == "s": my = 0.5
                elif key == "a": mx = -0.7
                elif key == "d": mx = 0.7
                elif key == " ":
                    show_cursor()
                    txt = input_echo_text()
                    hide_cursor()
                    if txt and cast_echo(player, signals, txt):
                        save_echoes(signals)
                        save_player_progress(player)
                        player["current_msg"] = "回声已沉入星流，永久封存。"
                elif key == "h":
                    help_show = not help_show
                elif key == "q":
                    break
            if mx != 0 or my != 0:
                player["x"] = (player["x"] + mx) % WIDTH
                player["y"] = (player["y"] + my) % HEIGHT
                player["trail"].append((player["x"], player["y"]))
            # 裂隙生成
            if frame - last_rift_spawn_frame > RIFT_SPAWN_INTERVAL and len(rifts) < RIFT_MAX_COUNT:
                spawn_rift(stars)
                last_rift_spawn_frame = frame
            update_rifts()
            # 世界事件
            echo_count = len(safe_json_load(SAVE_FILE, []))
            event_type, event_def = check_world_events(frame, player, signals, echo_count)
            if event_type and event_def:
                apply_event_effects(event_type, event_def, signals, stars, player, frame)
                player["current_msg"] = event_def["announcement"]
            update_active_events(frame, signals, stars)
            # 更新
            update_stars(stars)
            update_signals(signals, stars, player)
            msg, tip = scan_message(player, signals)
            if msg:
                player["current_msg"] = msg + tip
            # 渲染
            clear_screen()
            print(render(stars, signals, player, rifts, frame))
            # UI
            milestone = get_current_milestone(player)
            print(f"{milestone[1]} [{milestone[2]}] 共鸣深度：{player['resonance_depth']}")
            if player["current_msg"]:
                print(f"▎{player['current_msg']}")
            print("WASD移动 | 空格留言 | H帮助 | Q退出")
            if help_show:
                print("-" * 40)
                print("⊙ 同路人回声 | ◉ 宇宙残响 | ◈ 裂隙区域")
                print("-" * 40)
            # 定期保存
            if frame % 250 == 0:
                save_echoes(signals)
                save_player_progress(player)
            time.sleep(0.075)
            frame += 1
    except KeyboardInterrupt:
        pass
    finally:
        show_cursor()
        save_echoes(signals)
        save_player_progress(player)
        print("\n星穹已封存，你的回声依旧在星流中漂流。")

if __name__ == "__main__":
    main()