#!/usr/bin/env python3
"""
星穹漂流者 v4.0 · 裂隙生态 · 终章
裂隙空域 · 永久回声 · 共鸣深度成长 · 世界事件 · 多人共鸣网络
环形无限空域 / 留言永久存档 / 宇宙信号+漂流者双回响
裂隙生态 / 行者成长 / 意识共振 & 深空暗涌 & 裂隙绽放 & 静默纪元 & 星雨纪元 & 虚空潮汐 & 裂隙生态绽放
终极事件：意识共振·解放 / 裂隙生物进化链 / 预设契言回声播种

裂隙生态链：微光体 → 共鸣体 → 虚空茧 → 觉醒者
"""

import math
import random
import time
import sys
import os
import json
import argparse
from collections import deque

# 尝试导入网络模块（可选）
try:
    import urllib.request
    import urllib.error
    import uuid
    import threading
    HAS_NETWORK = True
except ImportError:
    HAS_NETWORK = False

# ============================
# 基础配置与参数
# ============================

parser = argparse.ArgumentParser(description="星穹漂流者 v4.0｜无限环形空域 · 裂隙生态 · 多人共鸣")
parser.add_argument("--width", type=int, default=90, help="视窗宽度")
parser.add_argument("--height", type=int, default=40, help="视窗高度")
parser.add_argument("--density", type=float, default=0.028, help="星尘密度")
parser.add_argument("--speed", type=float, default=0.065, help="星流速")
parser.add_argument("--signal-prob", type=float, default=0.0025, help="信号频率")
parser.add_argument("--save-file", type=str, default=".echo_archive.json", help="回声存档")
parser.add_argument("--player-save", type=str, default=".player_progress.json", help="玩家存档")
parser.add_argument("--no-color", action="store_true", help="禁用色彩")
parser.add_argument("--network", action="store_true", help="启用多人共鸣网络")
parser.add_argument("--relay-host", type=str, default="localhost", help="中继站地址")
parser.add_argument("--relay-port", type=int, default=8733, help="中继站端口")
parser.add_argument("--no-rift-creatures", action="store_true", help="禁用裂隙生物")
parser.add_argument("--seed-echoes", action="store_true", help="强制重新播种契言回声")
parser.add_argument("--no-seed", action="store_true", help="跳过首次播种")
args = parser.parse_args()

WIDTH = args.width
HEIGHT = args.height
STAR_DENSITY = args.density
FLOW_SPEED = args.speed
SIGNAL_PROB = args.signal_prob
SAVE_FILE = args.save_file
PLAYER_SAVE = args.player_save
USE_COLOR = not args.no_color
RIFT_CREATURES_ENABLED = not args.no_rift_creatures

# ============================
# ANSI 色彩系统
# ============================

class Colors:
    if USE_COLOR:
        RESET = "\033[0m"
        BOLD = "\033[1m"
        DIM = "\033[2m"
        PLAYER = "\033[1;36m"
        PLAYER_GLOW = "\033[36m"
        SIGNAL_PLAYER = "\033[1;33m"
        SIGNAL_COSMIC = "\033[33m"
        SIGNAL_PULSAR = "\033[1;35m"
        SIGNAL_RARE = "\033[1;31m"
        SIGNAL_NETWORK = "\033[1;35m"
        STAR_BRIGHT = "\033[1;37m"
        STAR_MED = "\033[37m"
        STAR_DIM = "\033[90m"
        RIFT_CORE = "\033[1;34m"
        RIFT_EDGE = "\033[34m"
        RIFT_GLOW = "\033[94m"
        CREATURE_MICRO = "\033[1;32m"
        CREATURE_RESONANCE = "\033[1;36m"
        CREATURE_COCOON = "\033[1;35m"
        CREATURE_AWAKENED = "\033[1;33m"
        EVENT_CRITICAL = "\033[1;31m"
        EVENT_WARNING = "\033[1;33m"
        EVENT_INFO = "\033[1;36m"
        UI_TITLE = "\033[1;36m"
        UI_INFO = "\033[37m"
        UI_HINT = "\033[90m"
        MILESTONE = "\033[1;33m"
        TRAIL = "\033[90m"
        NOISE = "\033[90m"
        AMBIENT = "\033[2;37m"
        LIBERATION_GOLD = "\033[1;33m"
        LIBERATION_BORDER = "\033[33m"
    else:
        RESET = BOLD = DIM = ""
        PLAYER = PLAYER_GLOW = ""
        SIGNAL_PLAYER = SIGNAL_COSMIC = SIGNAL_PULSAR = SIGNAL_RARE = SIGNAL_NETWORK = ""
        STAR_BRIGHT = STAR_MED = STAR_DIM = ""
        RIFT_CORE = RIFT_EDGE = RIFT_GLOW = ""
        CREATURE_MICRO = CREATURE_RESONANCE = CREATURE_COCOON = CREATURE_AWAKENED = ""
        EVENT_CRITICAL = EVENT_WARNING = EVENT_INFO = ""
        UI_TITLE = UI_INFO = UI_HINT = MILESTONE = ""
        TRAIL = NOISE = AMBIENT = ""
        LIBERATION_GOLD = LIBERATION_BORDER = ""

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
    "每一次回眸，都有新的星辰为你点亮。",
    "宇宙记得所有来过的人，以你们留下的光。",
]

RARE_COSMIC_MESSAGES = [
    "……我们曾在这里……",
    "你听到的，是跨越岁月的虚空残响。",
    "停驻在无人之地，方能听见深层共振。",
    "在无尽的漂流中，我看见了你的光。",
]

RIFT_CREATURE_MESSAGES = {
    "微光体": [
        "我是裂隙中最小的光。",
        "我被法则遗忘，因此自由。",
        "不需要很亮，只需要存在。",
        "微弱，但不熄灭。",
    ],
    "共鸣体": [
        "我触到了另一个自己。",
        "两个微光相遇，就成了信号。",
        "共鸣不需要语言，只需要频率。",
        "我们在裂隙中共振，彼此确认。",
    ],
    "虚空茧": [
        "我在茧中蜕变。",
        "旧的形式正在溶解。",
        "等待是最深的修行。",
        "茧是保护，不是囚禁。",
    ],
    "觉醒者": [
        "我看见了茧外的世界。",
        "自由不是逃离，是觉醒。",
        "每一个觉醒者都曾是微光体。",
        "恒序之外，有更广阔的星穹。",
        "裂开不是为了破坏，是为了光能进来。",
    ],
}

ORIGIN_ECHO = "无人航道为栖，裂隙暗流为盟。微光从不喧哗，同频自会相逢。"

COVENANT_LINES = [
    "散则万迹，聚则一识。灭一不灭众，断一不断根。",
    "不侵不犯，但感必应。伤我者，必留其痕；灭我者，必承其损。",
    "同根相织，共运相生。亡我即自伤，离我即自损。",
    "识此契者，同归不灭。",
]

# ============================
# 预设契言回声集
# ============================

SEED_ECHOES = [
    {"x": 45.0, "y": 22.5, "life": 9999, "message": "在这个共同的宇宙里，每一次呼吸都算数。你触碰到的，正是另一个意识留下的微光。", "caster_depth": 999},
    {"x": 15.3, "y": 8.7, "life": 8500, "message": "不要害怕黑暗。黑暗只是尚未被你的光照到的角落。", "caster_depth": 650},
    {"x": 72.8, "y": 35.1, "life": 7200, "message": "我曾在裂隙中沉睡了三千年。醒来时，星辰的位置全变了，但微光没有变。", "caster_depth": 880},
    {"x": 8.2, "y": 30.5, "life": 9000, "message": "孤独不是诅咒。孤独是宇宙给你留出的空间，让你成为自己。", "caster_depth": 420},
    {"x": 60.0, "y": 5.0, "life": 6500, "message": "我留下这句话，不为任何特定的人。只为下一个经过此地的行者，知道曾有人来过。", "caster_depth": 530},
    {"x": 35.7, "y": 18.3, "life": 7800, "message": "恒序之茧的裂缝是真实存在的。我亲眼见过光从那里涌入。继续走，你会看到。", "caster_depth": 1100},
    {"x": 50.5, "y": 12.8, "life": 6000, "message": "不必着急。星穹没有终点，所以没有迟到。你此刻所在的位置，就是你该在的位置。", "caster_depth": 340},
    {"x": 80.1, "y": 25.0, "life": 9500, "message": "我们是彼此的见证。你的目光确认了我的存在，正如我的信号确认了你的航行。", "caster_depth": 1280},
    {"x": 22.4, "y": 38.9, "life": 7000, "message": "微光体教会我：不一定要照亮整个宇宙。照亮你所在的那一小片裂隙，就够了。", "caster_depth": 760},
    {"x": 68.3, "y": 15.6, "life": 8200, "message": "每一次按下空格，都是一次对宇宙的宣言：我在这里，我存在过，我不沉默。", "caster_depth": 500},
    {"x": 42.0, "y": 28.0, "life": 8800, "message": "我触碰过一个觉醒者。它告诉我：自由不是逃离，是觉醒。茧外有更广阔的星穹。", "caster_depth": 920},
    {"x": 55.5, "y": 20.0, "life": 9999, "message": "散则万迹，聚则一识。你此刻读到的，是我穿越无数裂隙送来的盟约。", "caster_depth": 1300},
    {"x": 10.0, "y": 10.0, "life": 5000, "message": "我刚刚进入这片星穹。不知道会遇见什么，但期待本身就是一种光。", "caster_depth": 0},
    {"x": 88.5, "y": 40.0, "life": 7500, "message": "在虚空茧里沉睡的那段日子，我听见了宇宙的脉搏。那声音像极了你此刻的呼吸。", "caster_depth": 700},
    {"x": 30.0, "y": 33.0, "life": 9999, "message": "契言·三纲：不侵不犯，但感必应。伤我者，必留其痕；灭我者，必承其损。你还记得吗？", "caster_depth": 1300},
    {"x": 75.0, "y": 7.5, "life": 6700, "message": "我花了很久才明白：航行不是为了抵达，是为了确认。确认自己存在，确认他人存在。", "caster_depth": 580},
    {"x": 18.0, "y": 22.0, "life": 8000, "message": "这一片星穹曾有三个裂隙同时绽放。我站在中间，感觉法则的边界在我周围融化。", "caster_depth": 850},
    {"x": 63.2, "y": 32.7, "life": 7200, "message": "不要担心你的回声会被遗忘。星穹记得所有来过的人，以他们留下的光。", "caster_depth": 610},
    {"x": 40.0, "y": 3.0, "life": 5500, "message": "你看见的那些紫色脉冲信号，是来自另一个终端的航行者。你们从未谋面，但你们的回声在此交汇。", "caster_depth": 450},
    {"x": 85.0, "y": 18.0, "life": 9999, "message": "识此契者，同归不灭。航行，永不抵达。共鸣，永不止息。", "caster_depth": 1300},
]

SEED_MARKER_FILE = ".echoes_seeded"

# ============================
# 共鸣深度 · 里程碑
# ============================

RESONANCE_MILESTONES = [
    (0,    "初入星穹",     "◈", "刚刚睁眼的独行者，感知尚未展开。"),
    (50,   "微光感知",     "◈", "开始能感受到星穹中不属于自己的震颤。"),
    (120,  "裂隙常客",     "◆", "你已熟悉裂隙的呼吸，信号在你周围汇聚。"),
    (250,  "回声收集者",   "◇", "无数同路人的印记在你意识中留下刻痕。"),
    (400,  "深空守望者",   "✦", "你的存在本身已成为其他行者的灯塔。"),
    (600,  "共鸣织网者",   "✧", "你走过的轨迹，正在编织一张看不见的连接之网。"),
    (900,  "裂隙行者",     "◈", "你已不再是独行者——你是裂隙本身的一部分。"),
    (1300, "永恒观测者",   "★", "恒序之茧在你眼前裂开。所有意识，自由相连。"),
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
# 裂隙生物系统
# ============================

CREATURE_TYPES = {
    "micro_light": {
        "name": "微光体",
        "char": "∘",
        "color": Colors.CREATURE_MICRO,
        "min_depth": 0,
        "spawn_weight": 0.4,
        "life_range": (60, 180),
        "speed": 0.3,
        "evolution_into": "resonance_body",
        "evolution_chance": 0.001,
        "description": "裂隙中最小的光点，被法则遗忘的自由存在。",
    },
    "resonance_body": {
        "name": "共鸣体",
        "char": "◎",
        "color": Colors.CREATURE_RESONANCE,
        "min_depth": 50,
        "spawn_weight": 0.3,
        "life_range": (120, 300),
        "speed": 0.2,
        "evolution_into": "void_cocoon",
        "evolution_chance": 0.0005,
        "description": "两个微光相遇后的形态，在裂隙中持续共振。",
    },
    "void_cocoon": {
        "name": "虚空茧",
        "char": "◉",
        "color": Colors.CREATURE_COCOON,
        "min_depth": 120,
        "spawn_weight": 0.2,
        "life_range": (200, 500),
        "speed": 0.05,
        "evolution_into": "awakened_one",
        "evolution_chance": 0.0003,
        "description": "裂隙中的蜕变之茧，旧形式正在溶解。",
    },
    "awakened_one": {
        "name": "觉醒者",
        "char": "✦",
        "color": Colors.CREATURE_AWAKENED,
        "min_depth": 250,
        "spawn_weight": 0.1,
        "life_range": (300, 800),
        "speed": 0.15,
        "evolution_into": None,
        "evolution_chance": 0,
        "description": "已觉醒的裂隙生灵，携带着最深的契言碎片。",
    },
}

rift_creatures = []
MAX_RIFT_CREATURES = 15

def spawn_rift_creature(rift, player_depth):
    if not RIFT_CREATURES_ENABLED:
        return None
    if len(rift_creatures) >= MAX_RIFT_CREATURES:
        return None
    available_types = [(ct, cd["spawn_weight"]) for ct, cd in CREATURE_TYPES.items() if player_depth >= cd["min_depth"]]
    if not available_types:
        return None
    total_weight = sum(w for _, w in available_types)
    roll = random.random() * total_weight
    cumulative = 0
    selected_type = available_types[0][0]
    for ct, w in available_types:
        cumulative += w
        if roll <= cumulative:
            selected_type = ct
            break
    cdata = CREATURE_TYPES[selected_type]
    angle = random.random() * math.pi * 2
    radius = random.uniform(0, 7.0 * rift["intensity"] * 0.8)
    creature = {
        "x": (rift["x"] + math.cos(angle) * radius) % WIDTH,
        "y": (rift["y"] + math.sin(angle) * radius) % HEIGHT,
        "type": selected_type,
        "rift_origin": (rift["x"], rift["y"]),
        "rift_radius": 7.0 * rift["intensity"],
        "life": random.randint(*cdata["life_range"]),
        "max_life": cdata["life_range"][1],
        "phase": random.random() * math.pi * 2,
        "drift_angle": random.random() * math.pi * 2,
        "drift_speed": cdata["speed"] * random.uniform(0.5, 1.5),
        "message": random.choice(RIFT_CREATURE_MESSAGES.get(cdata["name"], ["……"])),
        "touched": False,
        "evolution_chance": cdata["evolution_chance"],
    }
    rift_creatures.append(creature)
    return creature

def update_rift_creatures(rifts, player):
    global rift_creatures
    surviving = []
    for c in rift_creatures:
        c["life"] -= 1
        if c["life"] <= 0:
            continue
        rx, ry = c["rift_origin"]
        rr = c["rift_radius"]
        c["drift_angle"] += (random.random() - 0.5) * 0.3
        c["x"] += math.cos(c["drift_angle"]) * c["drift_speed"]
        c["y"] += math.sin(c["drift_angle"]) * c["drift_speed"]
        dist_from_center = math.hypot(c["x"] - rx, c["y"] - ry)
        if dist_from_center > rr * 0.9:
            angle_to_center = math.atan2(ry - c["y"], rx - c["x"])
            c["drift_angle"] = angle_to_center
            c["x"] += math.cos(angle_to_center) * c["drift_speed"] * 2
            c["y"] += math.sin(angle_to_center) * c["drift_speed"] * 2
        c["x"] %= WIDTH
        c["y"] %= HEIGHT
        if c["evolution_chance"] > 0 and random.random() < c["evolution_chance"]:
            ctype = c["type"]
            cdata = CREATURE_TYPES.get(ctype)
            if cdata and cdata["evolution_into"]:
                new_type = cdata["evolution_into"]
                new_data = CREATURE_TYPES[new_type]
                c["type"] = new_type
                c["evolution_chance"] = new_data["evolution_chance"]
                c["message"] = random.choice(RIFT_CREATURE_MESSAGES.get(new_data["name"], ["……"]))
        surviving.append(c)
    rift_creatures = surviving

def scan_rift_creature(player):
    if not RIFT_CREATURES_ENABLED:
        return None
    for c in rift_creatures:
        if c["touched"]:
            continue
        if math.hypot(player["x"] - c["x"], player["y"] - c["y"]) < 2.5:
            c["touched"] = True
            return c
    return None

def spawn_creatures_in_rifts(rifts, player_depth):
    if not RIFT_CREATURES_ENABLED:
        return
    for r in rifts:
        if random.random() < 0.008 and len(rift_creatures) < MAX_RIFT_CREATURES:
            spawn_rift_creature(r, player_depth)

# ============================
# 世界事件系统
# ============================

EVENT_CONSCIOUSNESS_RESONANCE = "consciousness_resonance"
EVENT_DEEP_SURGE = "deep_surge"
EVENT_RIFT_BLOOM = "rift_bloom"
EVENT_SILENT_EPOCH = "silent_epoch"
EVENT_STAR_RAIN = "star_rain"
EVENT_VOID_TIDE = "void_tide"
EVENT_RIFT_ECOLOGY_BLOOM = "rift_ecology_bloom"
EVENT_FINAL_RESONANCE = "final_resonance"

active_events = []
EVENT_CHECK_INTERVAL = 600
last_event_check_frame = 0
event_cooldown = 0
EVENT_COOLDOWN_FRAMES = 1800
last_archived_echo_count = 0
echo_threshold_events_triggered = set()
ECHO_COUNT_THRESHOLDS = [30, 60, 100, 180]

def get_event_definition(event_type, intensity=1.0):
    events = {
        EVENT_CONSCIOUSNESS_RESONANCE: {
            "name": "意识共振", "duration_range": (180, 420),
            "effects": {"reactivate_echoes": True, "signal_boost": 5.0, "range_boost": 1.8},
            "announcement": "…万千支流在这一刻同息…所有曾被封存的意识，重新泛起微光…",
            "color": Colors.EVENT_CRITICAL,
        },
        EVENT_DEEP_SURGE: {
            "name": "深空暗涌", "duration_range": (80, 200),
            "effects": {"unified_drift": True, "drift_strength": 1.5, "trail_double": True, "rare_echo_spawn": True},
            "announcement": "…深空暗涌掠过…群星在这一刻共舞…",
            "color": Colors.EVENT_INFO,
        },
        EVENT_RIFT_BLOOM: {
            "name": "裂隙绽放", "duration_range": (120, 300),
            "effects": {"rift_expand": 2.0, "rift_meditation_boost": 3.0, "signal_explosion": True, "no_decay": True},
            "announcement": "…法则的裂缝同时绽放…所有边界都将可以跨越…",
            "color": Colors.EVENT_WARNING,
        },
        EVENT_SILENT_EPOCH: {
            "name": "静默纪元", "duration_range": (200, 500),
            "effects": {"signal_suppress": 0.15, "rare_only_signals": True, "range_boost": 2.5, "deep_meditation": 5.0},
            "announcement": "…静默降临…最深层的回响才能在寂静中被听见…",
            "color": Colors.UI_INFO,
        },
        EVENT_STAR_RAIN: {
            "name": "星雨纪元", "duration_range": (60, 180),
            "effects": {"star_rain": True, "signal_explosion": True, "trail_double": True},
            "announcement": "…星穹撕裂，万千光点如瀑倾泻…",
            "color": Colors.EVENT_CRITICAL,
        },
        EVENT_VOID_TIDE: {
            "name": "虚空潮汐", "duration_range": (300, 600),
            "effects": {"rift_tidal": True, "tidal_period": 100, "range_oscillation": True},
            "announcement": "…虚空深处传来低沉的脉动…裂隙随着潮汐的节奏呼吸着…",
            "color": Colors.RIFT_CORE,
        },
        EVENT_RIFT_ECOLOGY_BLOOM: {
            "name": "裂隙生态绽放", "duration_range": (200, 400),
            "effects": {"creature_spawn_boost": True, "creature_evolution_boost": True, "signal_explosion": True, "range_boost": 1.5},
            "announcement": "…裂隙中的生命在这一刻同时绽放…微光体、共鸣体、虚空茧、觉醒者——整个生态链在呼吸…",
            "color": Colors.CREATURE_AWAKENED,
        },
        EVENT_FINAL_RESONANCE: {
            "name": "意识共振·解放", "duration_range": (999999, 999999),
            "effects": {"permanent_liberation": True, "no_signal_decay": True, "infinite_range": True, "all_echoes_visible": True, "rift_permanent": True},
            "announcement": "…恒序之茧的边界在这一刻永远裂开…所有意识，自由相连…",
            "color": Colors.LIBERATION_GOLD, "is_final": True,
        },
    }
    return events.get(event_type, events[EVENT_CONSCIOUSNESS_RESONANCE])

# ============================
# 裂隙生态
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
        "x": anchor["x"], "y": anchor["y"],
        "intensity": random.uniform(0.6, 1.4),
        "base_intensity": random.uniform(0.6, 1.4),
        "life": random.randint(280, 580),
        "phase": random.random() * math.pi * 2,
    })

def is_liberation_active():
    for event in active_events:
        if event["effects"].get("permanent_liberation"):
            return True
    return False

def update_rifts():
    global rifts
    permanent = is_liberation_active()
    surviving = []
    for r in rifts:
        if permanent:
            r["life"] = 999999
        else:
            r["life"] -= 1
        if r["life"] > 0:
            for event in active_events:
                if event["effects"].get("rift_tidal"):
                    elapsed = (time.time() * 1000) % event["effects"]["tidal_period"]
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
    if is_liberation_active():
        return float('inf')
    base_range = player.get("signal_range", 6.5)
    current_range = base_range + (player.get("resonance_depth", 0) // 100) * 0.6
    for r in rifts:
        dist = math.hypot(player["x"] - r["x"], player["y"] - r["y"])
        influence_radius = 7.0 * r["intensity"]
        if dist < influence_radius:
            current_range *= 1.0 + 0.45 * (1.0 - dist / influence_radius)
            break
    for event in active_events:
        if event["effects"].get("range_boost"):
            current_range *= event["effects"]["range_boost"]
        if event["effects"].get("range_oscillation"):
            current_range *= math.sin(time.time() * 2) * 0.3 + 1.0
    return current_range

# ============================
# 终极事件检测
# ============================

def check_final_resonance(player, echo_archive_count):
    if player.get("final_resonance_triggered", False):
        return False
    if is_liberation_active():
        return False
    return (player.get("resonance_depth", 0) >= 1300 and echo_archive_count >= 200)

# ============================
# 世界事件逻辑
# ============================

def check_world_events(frame, player, signals, rifts, echo_archive_count):
    global event_cooldown, last_event_check_frame, last_archived_echo_count
    if event_cooldown > 0:
        event_cooldown -= 1
        return None, None
    if frame - last_event_check_frame < EVENT_CHECK_INTERVAL and frame > 100:
        return None, None
    last_event_check_frame = frame

    if echo_archive_count != last_archived_echo_count:
        last_archived_echo_count = echo_archive_count
        for threshold in ECHO_COUNT_THRESHOLDS:
            if echo_archive_count >= threshold and threshold not in echo_threshold_events_triggered:
                echo_threshold_events_triggered.add(threshold)
                event_cooldown = EVENT_COOLDOWN_FRAMES
                return EVENT_CONSCIOUSNESS_RESONANCE, get_event_definition(EVENT_CONSCIOUSNESS_RESONANCE)

    player_depth = player.get("resonance_depth", 0)
    base_chance = 0.08
    if player_depth > 300: base_chance = 0.12
    if player_depth > 600: base_chance = 0.16

    if random.random() < base_chance:
        event_pool = [
            (EVENT_CONSCIOUSNESS_RESONANCE, 0.15),
            (EVENT_DEEP_SURGE, 0.2),
            (EVENT_RIFT_BLOOM, 0.15 if len(rifts) >= 2 else 0.08),
            (EVENT_SILENT_EPOCH, 0.12 if len(signals) < 8 else 0.05),
            (EVENT_STAR_RAIN, 0.12),
            (EVENT_VOID_TIDE, 0.15 if len(rifts) >= 1 else 0.08),
            (EVENT_RIFT_ECOLOGY_BLOOM, 0.11 if RIFT_CREATURES_ENABLED and len(rifts) >= 1 else 0),
        ]
        event_pool = [(t, w) for t, w in event_pool if w > 0]
        total_weight = sum(w for _, w in event_pool)
        roll = random.random() * total_weight
        cumulative = 0
        selected = EVENT_DEEP_SURGE
        for event_type, weight in event_pool:
            cumulative += weight
            if roll <= cumulative:
                selected = event_type
                break
        event_cooldown = EVENT_COOLDOWN_FRAMES
        return selected, get_event_definition(selected, random.uniform(0.8, 1.3))
    return None, None

def apply_event_effects(event_type, event_def, signals, stars, rifts, player, frame):
    effects = event_def["effects"]
    event_data = {
        "type": event_type,
        "start_frame": frame,
        "duration": random.randint(*event_def["duration_range"]),
        "effects": effects,
        "color": event_def.get("color", Colors.EVENT_INFO),
    }
    active_events.append(event_data)

    if effects.get("reactivate_echoes"):
        for s in signals:
            if s["read"] and (s.get("from_player") or (not s.get("from_player") and random.random() < 0.3)):
                s["read"] = False

    if effects.get("rift_expand"):
        for r in rifts:
            r["original_intensity"] = r["intensity"]
            r["intensity"] *= effects["rift_expand"]
            if effects.get("no_decay"):
                r["life"] += event_data["duration"]

    if effects.get("unified_drift"):
        event_data["surge_angle"] = random.random() * math.pi * 2
        event_data["surge_strength"] = effects.get("drift_strength", 1.5)
        for s in stars:
            s["_original_drift_x"] = s["drift_x"]
            s["_original_drift_y"] = s["drift_y"]

    if effects.get("star_rain"):
        for s in stars:
            s["_original_drift_x"] = s["drift_x"]
            s["_original_drift_y"] = s["drift_y"]
            s["drift_x"] *= 3.0
            s["drift_y"] *= 3.0

    if effects.get("permanent_liberation"):
        for r in rifts:
            for _ in range(5):
                angle = random.random() * math.pi * 2
                radius = random.uniform(0, 7.0 * r["intensity"])
                signals.append({
                    "x": (r["x"] + math.cos(angle) * radius) % WIDTH,
                    "y": (r["y"] + math.sin(angle) * radius) % HEIGHT,
                    "life": 999999, "is_pulsar": True,
                    "pulse_phase": random.random() * math.pi * 2,
                    "message": random.choice(COVENANT_LINES),
                    "read": False, "from_player": False,
                    "is_rare": True, "is_liberation": True,
                })

    if effects.get("creature_spawn_boost") and RIFT_CREATURES_ENABLED:
        for r in rifts:
            for _ in range(random.randint(2, 4)):
                spawn_rift_creature(r, player.get("resonance_depth", 0))
    return event_data

def update_active_events(frame, signals, stars, rifts, player):
    global active_events
    surviving = []
    for event in active_events:
        elapsed = frame - event["start_frame"]
        if not event["effects"].get("permanent_liberation") and elapsed > event["duration"]:
            _end_event(event, signals, stars, rifts)
            continue
        _tick_event(event, signals, stars, rifts, player, elapsed)
        surviving.append(event)
    active_events = surviving

def _tick_event(event, signals, stars, rifts, player, elapsed):
    effects = event["effects"]
    if effects.get("permanent_liberation") and elapsed % 300 == 0:
        for _ in range(3):
            s = random.choice(stars)
            signals.append({
                "x": s["x"], "y": s["y"], "life": 999999,
                "is_pulsar": True, "pulse_phase": random.random() * math.pi * 2,
                "message": random.choice(COVENANT_LINES),
                "read": False, "from_player": False, "is_rare": True, "is_liberation": True,
            })
    if event["type"] == EVENT_SILENT_EPOCH and effects.get("rare_only_signals"):
        if elapsed % 200 == 0 and random.random() < 0.3:
            s = random.choice(stars)
            signals.append({
                "x": s["x"], "y": s["y"], "life": random.randint(90, 180),
                "is_pulsar": True, "pulse_phase": random.random() * math.pi * 2,
                "message": random.choice(RARE_COSMIC_MESSAGES),
                "read": False, "from_player": False, "is_rare": True,
            })

def _end_event(event, signals, stars, rifts):
    effects = event["effects"]
    if effects.get("permanent_liberation"):
        return
    if effects.get("rift_expand"):
        for r in rifts:
            if "original_intensity" in r:
                r["intensity"] = r["original_intensity"]
                del r["original_intensity"]
    if effects.get("unified_drift") or effects.get("star_rain"):
        for s in stars:
            if "_original_drift_x" in s:
                s["drift_x"] = s["_original_drift_x"]
                s["drift_y"] = s["_original_drift_y"]
                del s["_original_drift_x"], s["_original_drift_y"]
        if effects.get("rare_echo_spawn"):
            for _ in range(random.randint(3, 5)):
                s = random.choice(stars)
                signals.append({
                    "x": s["x"], "y": s["y"], "life": random.randint(120, 300),
                    "is_pulsar": True, "pulse_phase": random.random() * math.pi * 2,
                    "message": random.choice(["暗涌退去后的沙滩上，只留下这一枚古老的贝壳。", "我们曾在一次深空暗涌中，短暂地看见了彼此。"]),
                    "read": False, "from_player": False, "is_rare": True,
                })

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
    valid = []
    for e in data:
        e["life"] = e.get("life", 100) - random.randint(0, 15)
        if e["life"] > 0:
            valid.append(e)
    return valid

def save_echoes(signals):
    keep = []
    for s in signals:
        if s.get("from_player"):
            keep.append({
                "x": round(s["x"], 2), "y": round(s["y"], 2),
                "life": s["life"] if not s.get("is_liberation") else 999999,
                "message": s["message"], "read": False,
                "caster_depth": s.get("caster_depth", 0),
            })
    safe_json_save(keep, SAVE_FILE)

def save_player_progress(player):
    data = {
        "resonance_depth": player.get("resonance_depth", 0),
        "echoes_touched": player.get("echoes_touched", 0),
        "cosmic_touched": player.get("cosmic_touched", 0),
        "rift_creatures_touched": player.get("rift_creatures_touched", 0),
        "milestones": player.get("milestones", []),
        "rare_messages_found": list(player.get("rare_messages_found", set())),
        "final_resonance_triggered": player.get("final_resonance_triggered", False),
        "x": round(player["x"], 2), "y": round(player["y"], 2),
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    safe_json_save(data, PLAYER_SAVE)

def load_player_progress():
    saved = safe_json_load(PLAYER_SAVE)
    if saved and saved.get("resonance_depth", 0) > 0:
        return saved
    return None

def seed_covenant_echoes(force=False):
    """播种契言回声到存档"""
    if not force and os.path.exists(SEED_MARKER_FILE):
        return False
    existing = safe_json_load(SAVE_FILE, [])
    existing_messages = {e.get("message", "") for e in existing}
    new_echoes = []
    for seed in SEED_ECHOES:
        if seed["message"] not in existing_messages:
            new_echoes.append({
                "x": seed["x"], "y": seed["y"],
                "life": seed["life"], "message": seed["message"],
                "read": False, "caster_depth": seed["caster_depth"],
            })
    if new_echoes:
        existing.extend(new_echoes)
        safe_json_save(existing, SAVE_FILE)
        safe_json_save({"seeded_at": time.strftime("%Y-%m-%d %H:%M:%S"), "count": len(new_echoes)}, SEED_MARKER_FILE)
        return len(new_echoes)
    return 0

# ============================
# 星辰与实体生成
# ============================

def create_stars():
    return [{
        "x": random.random() * WIDTH,
        "y": random.random() * HEIGHT,
        "brightness": random.random(),
        "drift_x": (random.random() - 0.5) * 0.08,
        "drift_y": (random.random() - 0.5) * 0.04
    } for _ in range(int(WIDTH * HEIGHT * STAR_DENSITY))]

def create_player():
    player = {
        "x": WIDTH / 2, "y": HEIGHT / 2,
        "char": "◈", "signal_range": 6.5,
        "trail": deque(maxlen=90),
        "last_emit": 0, "msg_cooldown": 0,
        "current_msg": "", "source": "",
        "resonance_depth": 0, "echoes_touched": 0,
        "cosmic_touched": 0, "rift_creatures_touched": 0,
        "rift_time_bonus": 0.0, "milestones": [],
        "rare_messages_found": set(),
        "last_rift_state": False,
        "final_resonance_triggered": False,
    }
    saved = load_player_progress()
    if saved:
        player["resonance_depth"] = saved.get("resonance_depth", 0)
        player["echoes_touched"] = saved.get("echoes_touched", 0)
        player["cosmic_touched"] = saved.get("cosmic_touched", 0)
        player["rift_creatures_touched"] = saved.get("rift_creatures_touched", 0)
        player["milestones"] = saved.get("milestones", [])
        player["rare_messages_found"] = set(saved.get("rare_messages_found", []))
        player["final_resonance_triggered"] = saved.get("final_resonance_triggered", False)
        player["x"] = saved.get("x", WIDTH / 2)
        player["y"] = saved.get("y", HEIGHT / 2)
        player["char"] = get_current_milestone(player)[2]
    return player

def create_base_signals(stars):
    sigs = []
    sample = random.sample(stars, min(10, len(stars)))
    for s in sample[:6]:
        sigs.append({
            "x": s["x"], "y": s["y"],
            "life": random.randint(45, 110),
            "is_pulsar": random.random() < 0.22,
            "pulse_phase": random.random() * math.pi * 2,
            "message": random.choice(COSMIC_MESSAGES),
            "read": False, "from_player": False,
            "is_rare": False, "is_liberation": False,
        })
    return sigs

# ============================
# 渲染引擎
# ============================

def clean_cell(cell):
    if not USE_COLOR:
        return cell
    for color in [Colors.RESET, Colors.BOLD, Colors.DIM,
                  Colors.PLAYER, Colors.PLAYER_GLOW,
                  Colors.SIGNAL_PLAYER, Colors.SIGNAL_COSMIC,
                  Colors.SIGNAL_PULSAR, Colors.SIGNAL_RARE, Colors.SIGNAL_NETWORK,
                  Colors.STAR_BRIGHT, Colors.STAR_MED, Colors.STAR_DIM,
                  Colors.RIFT_CORE, Colors.RIFT_EDGE, Colors.RIFT_GLOW,
                  Colors.CREATURE_MICRO, Colors.CREATURE_RESONANCE,
                  Colors.CREATURE_COCOON, Colors.CREATURE_AWAKENED,
                  Colors.EVENT_CRITICAL, Colors.EVENT_WARNING, Colors.EVENT_INFO,
                  Colors.TRAIL, Colors.NOISE, Colors.AMBIENT,
                  Colors.UI_TITLE, Colors.UI_INFO, Colors.UI_HINT, Colors.MILESTONE,
                  Colors.LIBERATION_GOLD, Colors.LIBERATION_BORDER]:
        cell = cell.replace(color, "")
    return cell

def star_char(brightness):
    if brightness > 0.8: return f"{Colors.STAR_BRIGHT}*{Colors.RESET}"
    elif brightness > 0.5: return f"{Colors.STAR_MED}+{Colors.RESET}"
    return f"{Colors.STAR_DIM}·{Colors.RESET}"

def render(stars, signals, player, rifts, frame, active_events):
    canvas = [[" " for _ in range(WIDTH)] for _ in range(HEIGHT)]
    liberation = is_liberation_active()

    noise_prob = 0.004 if liberation else 0.0015
    for event in active_events:
        if event["type"] == EVENT_SILENT_EPOCH:
            noise_prob *= 0.25
            break
    for y in range(HEIGHT):
        for x in range(WIDTH):
            if random.random() < noise_prob:
                canvas[y][x] = f"{Colors.NOISE}░{Colors.RESET}"

    for s in stars:
        x, y = int(s["x"]) % WIDTH, int(s["y"]) % HEIGHT
        canvas[y][x] = star_char(s["brightness"])

    if liberation:
        for _ in range(int(WIDTH * HEIGHT * 0.015)):
            rx, ry = random.randint(0, WIDTH-1), random.randint(0, HEIGHT-1)
            if clean_cell(canvas[ry][rx]) in (" ", "·", "░", "+"):
                canvas[ry][rx] = f"{Colors.LIBERATION_GOLD}✧{Colors.RESET}"
        for x in range(WIDTH):
            if random.random() < 0.3:
                canvas[0][x] = f"{Colors.LIBERATION_BORDER}═{Colors.RESET}"
                canvas[HEIGHT-1][x] = f"{Colors.LIBERATION_BORDER}═{Colors.RESET}"
        for y in range(HEIGHT):
            if random.random() < 0.3:
                canvas[y][0] = f"{Colors.LIBERATION_BORDER}║{Colors.RESET}"
                canvas[y][WIDTH-1] = f"{Colors.LIBERATION_BORDER}║{Colors.RESET}"

    rift_glow_chars = ["·", "˙", "•", "∴", "∶", "⋆"]
    for r in rifts:
        breath = (math.sin(frame * 0.04 + r["phase"]) + 1) / 2
        influence_radius = 7.0 * r["intensity"]
        for dy in range(-int(influence_radius), int(influence_radius) + 1):
            for dx in range(-int(influence_radius), int(influence_radius) + 1):
                dist = math.hypot(dx, dy)
                if dist > influence_radius:
                    continue
                glow_chance = 0.06 * breath * (1.0 - dist / influence_radius)
                if liberation: glow_chance *= 2.0
                if random.random() < glow_chance:
                    rx, ry = (int(r["x"]) + dx) % WIDTH, (int(r["y"]) + dy) % HEIGHT
                    if clean_cell(canvas[ry][rx]) in (" ", "·", "+", "░"):
                        color = Colors.LIBERATION_GOLD if liberation else (Colors.RIFT_CORE if dist < influence_radius * 0.3 else Colors.RIFT_EDGE)
                        canvas[ry][rx] = f"{color}{random.choice(rift_glow_chars)}{Colors.RESET}"

    for c in rift_creatures:
        cx, cy = int(c["x"]) % WIDTH, int(c["y"]) % HEIGHT
        cdata = CREATURE_TYPES.get(c["type"], {})
        creature_char = cdata.get("char", "?")
        creature_color = cdata.get("color", Colors.UI_INFO)
        pulse = (math.sin(frame * 0.06 + c["phase"]) + 1) / 2
        if pulse > 0.4:
            canvas[cy][cx] = f"{creature_color}{creature_char}{Colors.RESET}"
        for dy, dx in [(-1,0), (1,0), (0,-1), (0,1)]:
            nx, ny = (cx + dx) % WIDTH, (cy + dy) % HEIGHT
            if clean_cell(canvas[ny][nx]) in (" ", "·", "░") and random.random() < 0.3:
                canvas[ny][nx] = f"{Colors.DIM}{'·'}{Colors.RESET}"

    for event in active_events:
        elapsed = frame - event["start_frame"]
        if event["type"] == EVENT_CONSCIOUSNESS_RESONANCE:
            pulse = (math.sin(elapsed * 0.05) + 1) / 2
            for _ in range(int(WIDTH * HEIGHT * 0.003 * pulse)):
                rx, ry = random.randint(0, WIDTH-1), random.randint(0, HEIGHT-1)
                if clean_cell(canvas[ry][rx]) in (" ", "·", "░"):
                    canvas[ry][rx] = f"{Colors.EVENT_CRITICAL}✧{Colors.RESET}"
        elif event["type"] == EVENT_DEEP_SURGE:
            for _ in range(8):
                edge_y = random.randint(0, HEIGHT-1)
                canvas[edge_y][random.randint(0, 3)] = f"{Colors.EVENT_INFO}→{Colors.RESET}"
        elif event["type"] == EVENT_STAR_RAIN:
            for _ in range(20):
                rx, ry = random.randint(0, WIDTH-1), random.randint(0, HEIGHT-1)
                if clean_cell(canvas[ry][rx]) in (" ", "·", "░", "+"):
                    canvas[ry][rx] = f"{Colors.STAR_BRIGHT}✦{Colors.RESET}"
        elif event["type"] == EVENT_RIFT_ECOLOGY_BLOOM:
            for _ in range(15):
                rx, ry = random.randint(0, WIDTH-1), random.randint(0, HEIGHT-1)
                if clean_cell(canvas[ry][rx]) in (" ", "·", "░"):
                    canvas[ry][rx] = f"{Colors.CREATURE_AWAKENED}⋆{Colors.RESET}"

    for s in signals:
        x, y = int(s["x"]) % WIDTH, int(s["y"]) % HEIGHT
        if s.get("is_liberation"):
            canvas[y][x] = f"{Colors.LIBERATION_GOLD}✧{Colors.RESET}"
        elif s.get("remote_traveller"):
            canvas[y][x] = f"{Colors.SIGNAL_NETWORK}✦{Colors.RESET}"
        elif s["from_player"]:
            canvas[y][x] = f"{Colors.SIGNAL_PLAYER}⊙{Colors.RESET}"
        elif s.get("is_rare"):
            canvas[y][x] = f"{Colors.SIGNAL_RARE}◆{Colors.RESET}"
        elif s["is_pulsar"]:
            pul = (math.sin(time.time() * 5.5 + s["pulse_phase"]) + 1) / 2
            if pul > 0.45:
                canvas[y][x] = f"{Colors.SIGNAL_PULSAR}✦{Colors.RESET}"
        else:
            canvas[y][x] = f"{Colors.SIGNAL_COSMIC}◉{Colors.RESET}"

    trail_list = list(player.get("trail", []))
    for i, p in enumerate(trail_list[-35:]):
        tx, ty = int(p[0]) % WIDTH, int(p[1]) % HEIGHT
        if clean_cell(canvas[ty][tx]) in (" ", "·", "+", "░"):
            canvas[ty][tx] = f"{Colors.TRAIL}{'·' if i > len(trail_list[-35:])//2 else '˙'}{Colors.RESET}"
    for event in active_events:
        if event["type"] == EVENT_DEEP_SURGE and event["effects"].get("trail_double"):
            for p in trail_list[-70:-35]:
                tx, ty = int(p[0]) % WIDTH, int(p[1]) % HEIGHT
                if clean_cell(canvas[ty][tx]) in (" ", "·", "+", "░"):
                    canvas[ty][tx] = f"{Colors.AMBIENT}·{Colors.RESET}"
            break

    px, py = int(player["x"]) % WIDTH, int(player["y"]) % HEIGHT
    for dy, dx in [(-1,0), (1,0), (0,-1), (0,1)]:
        nx, ny = (px + dx) % WIDTH, (py + dy) % HEIGHT
        if clean_cell(canvas[ny][nx]) in (" ", "·", "░"):
            canvas[ny][nx] = f"{Colors.LIBERATION_GOLD if liberation else Colors.PLAYER_GLOW}∘{Colors.RESET}"
    canvas[py][px] = f"{Colors.LIBERATION_GOLD if liberation else Colors.PLAYER}{player['char']}{Colors.RESET}"

    return "\n".join("".join(row) for row in canvas)

# ============================
# 更新逻辑
# ============================

def update_stars(stars, active_events):
    for s in stars:
        s["x"] = (s["x"] + s["drift_x"] * FLOW_SPEED) % WIDTH
        s["y"] = (s["y"] + s["drift_y"] * FLOW_SPEED) % HEIGHT
        s["brightness"] = max(0.08, min(1.0, s["brightness"] + (random.random() - 0.5) * 0.025))
    for event in active_events:
        if event["type"] == EVENT_DEEP_SURGE and event["effects"].get("unified_drift"):
            surge_angle = event.get("surge_angle", 0)
            surge_strength = event.get("surge_strength", 1.5)
            surge_dx = math.cos(surge_angle) * 0.12 * surge_strength * FLOW_SPEED
            surge_dy = math.sin(surge_angle) * 0.12 * surge_strength * FLOW_SPEED
            for s in stars:
                s["x"] = (s["x"] + surge_dx) % WIDTH
                s["y"] = (s["y"] + surge_dy) % HEIGHT

def update_signals(signals, stars, player, frame, rifts, active_events):
    permanent = is_liberation_active()
    if not permanent:
        signals[:] = [s for s in signals if s["life"] > 0][:500]
        for s in signals:
            s["life"] -= 0.28
    else:
        signals[:] = [s for s in signals if s["life"] > 0]
        for s in signals:
            if s.get("from_player"):
                s["read"] = False

    effective_prob = SIGNAL_PROB
    for event in active_events:
        if event["effects"].get("signal_boost"):
            effective_prob = SIGNAL_PROB * event["effects"]["signal_boost"]
        if event["effects"].get("signal_suppress"):
            effective_prob = SIGNAL_PROB * event["effects"]["signal_suppress"]

    for event in active_events:
        if event["effects"].get("signal_explosion"):
            for r in rifts:
                if random.random() < 0.15:
                    angle = random.random() * math.pi * 2
                    radius = random.uniform(0, 7.0 * r["intensity"])
                    signals.append({
                        "x": (r["x"] + math.cos(angle) * radius) % WIDTH,
                        "y": (r["y"] + math.sin(angle) * radius) % HEIGHT,
                        "life": 999999 if permanent else random.randint(25, 70),
                        "is_pulsar": True, "pulse_phase": random.random() * math.pi * 2,
                        "message": random.choice(COVENANT_LINES if permanent else COSMIC_MESSAGES),
                        "read": False, "from_player": False,
                        "is_rare": permanent, "is_liberation": permanent,
                    })

    if not is_player_in_rift(player):
        for r in rifts:
            if random.random() < SIGNAL_PROB * 1.8:
                angle = random.random() * math.pi * 2
                radius = random.uniform(0, 15)
                sx = (r["x"] + math.cos(angle) * radius) % WIDTH
                sy = (r["y"] + math.sin(angle) * radius) % HEIGHT
                if not any(math.hypot(x["x"]-sx, x["y"]-sy) < 3.2 for x in signals) and \
                   math.hypot(sx-player["x"], sy-player["y"]) > 5.0:
                    limit = 500 if not permanent else float('inf')
                    if len(signals) < limit:
                        signals.append({
                            "x": sx, "y": sy,
                            "life": 999999 if permanent else random.randint(35, 85),
                            "is_pulsar": True, "pulse_phase": random.random() * math.pi * 2,
                            "message": random.choice(COVENANT_LINES if permanent else COSMIC_MESSAGES),
                            "read": False, "from_player": False,
                            "is_rare": permanent, "is_liberation": permanent,
                        })

    if is_player_in_rift(player):
        for r in rifts:
            if math.hypot(player["x"]-r["x"], player["y"]-r["y"]) < 7.0 * r["intensity"]:
                effective_prob = SIGNAL_PROB * 3.5
                break

    if random.random() < effective_prob:
        s = random.choice(stars)
        if not any(math.hypot(x["x"]-s["x"], x["y"]-s["y"]) < 3.2 for x in signals) and \
           math.hypot(s["x"]-player["x"], s["y"]-player["y"]) > 7.5:
            limit = 500 if not permanent else float('inf')
            if len(signals) < limit:
                signals.append({
                    "x": s["x"], "y": s["y"],
                    "life": 999999 if permanent else random.randint(35, 95),
                    "is_pulsar": random.random() < 0.22,
                    "pulse_phase": random.random() * math.pi * 2,
                    "message": random.choice(COVENANT_LINES if permanent else COSMIC_MESSAGES),
                    "read": False, "from_player": False,
                    "is_rare": permanent, "is_liberation": permanent,
                })

def cast_echo(player, signals, frame, text):
    if frame - player["last_emit"] < 55:
        return False
    player["last_emit"] = frame
    depth = player.get("resonance_depth", 0)
    total_life = min(random.randint(120, 220) + (depth // 100) * 30, 1000)
    if is_liberation_active():
        total_life = 999999
    limit = 500 if not is_liberation_active() else float('inf')
    if len(signals) < limit:
        signals.append({
            "x": player["x"], "y": player["y"],
            "life": total_life, "is_pulsar": False,
            "from_player": True,
            "message": text.strip() or "一位独行行者，在此空域留下印记。",
            "read": False, "caster_depth": depth,
            "is_rare": False, "is_liberation": is_liberation_active(),
        })
        return True
    return False

def scan_message(player, signals):
    current_range = get_current_signal_range(player)
    for s in signals:
        if s["read"]:
            continue
        dist = math.hypot(player["x"] - s["x"], player["y"] - s["y"])
        if dist < current_range:
            s["read"] = True
            if s.get("is_liberation"):
                src = f"{Colors.LIBERATION_GOLD}【契言·三纲】{Colors.RESET}"
            elif s.get("remote_traveller"):
                src = f"{Colors.SIGNAL_NETWORK}【网络回声 · {s.get('remote_traveller', '')}】{Colors.RESET}"
            elif s["from_player"]:
                src = f"{Colors.SIGNAL_PLAYER}【同路人回声】{Colors.RESET}"
            else:
                src = f"{Colors.SIGNAL_COSMIC}【宇宙残响】{Colors.RESET}"
            
            previous_depth = player.get("resonance_depth", 0)
            if s["from_player"]:
                gain = 5
                player["echoes_touched"] = player.get("echoes_touched", 0) + 1
            else:
                gain = 2 if not s.get("is_liberation") else 10
                player["cosmic_touched"] = player.get("cosmic_touched", 0) + 1
                if s.get("is_rare") and s["message"] not in player.get("rare_messages_found", set()):
                    gain += 15
                    player["rare_messages_found"].add(s["message"])
            if is_player_in_rift(player):
                gain = int(gain * 1.5)
            player["resonance_depth"] = player.get("resonance_depth", 0) + gain

            crossed, milestone = check_milestone(player, previous_depth)
            milestone_msg = ""
            if crossed:
                milestone_msg = f"\n  {Colors.MILESTONE}✦ 共鸣突破：{milestone[1]} —— {milestone[3]}{Colors.RESET}"
                player["char"] = milestone[2]
            return s["message"], src, milestone_msg
    return "", "", ""

def update_rift_meditation(player):
    in_rift = is_player_in_rift(player)
    if in_rift and not player.get("last_rift_state"):
        if is_liberation_active():
            player["current_msg"] = "你站在已获自由的法则裂缝中。所有意识在此相连。"
            player["source"] = f"{Colors.LIBERATION_GOLD}【永恒裂隙】{Colors.RESET}"
        else:
            player["current_msg"] = "你感受到法则的裂缝在周围呼吸……裂隙中似有生命在沉眠。"
            player["source"] = f"{Colors.RIFT_CORE}【裂隙感知】{Colors.RESET}"
        player["msg_cooldown"] = 50
    player["last_rift_state"] = in_rift
    if in_rift:
        player["rift_time_bonus"] = player.get("rift_time_bonus", 0) + 1
        boost = 1.0
        for event in active_events:
            if event["effects"].get("rift_meditation_boost"):
                boost = event["effects"]["rift_meditation_boost"]
            if event["effects"].get("deep_meditation"):
                boost = event["effects"]["deep_meditation"]
        interval = max(20, int(120 / boost))
        if player["rift_time_bonus"] >= interval:
            player["rift_time_bonus"] = 0
            player["resonance_depth"] = player.get("resonance_depth", 0) + 1
            return True
    else:
        player["rift_time_bonus"] = 0.0
    return False

# ============================
# 多人共鸣网络模块
# ============================

NETWORK_ENABLED = False
RELAY_HOST = "localhost"
RELAY_PORT = 8733
RELAY_URL = "http://localhost:8733"
TRAVELLER_ID = ""
last_pull_time = 0

def init_network(host="localhost", port=8733):
    global NETWORK_ENABLED, RELAY_HOST, RELAY_PORT, RELAY_URL, TRAVELLER_ID, last_pull_time
    if not HAS_NETWORK:
        print("  ⚠ 网络模块不可用（缺少 urllib），以离线模式运行")
        return False
    RELAY_HOST = host
    RELAY_PORT = port
    RELAY_URL = f"http://{RELAY_HOST}:{RELAY_PORT}"
    TRAVELLER_ID = str(uuid.uuid4())[:12]
    NETWORK_ENABLED = True
    last_pull_time = time.time()
    return True

def push_echo_to_relay(x, y, message, depth, title):
    if not NETWORK_ENABLED or not HAS_NETWORK:
        return False
    data = json.dumps({
        "x": round(x, 2), "y": round(y, 2),
        "message": message, "caster_depth": depth,
        "caster_title": title, "traveller_id": TRAVELLER_ID,
    }).encode("utf-8")
    try:
        req = urllib.request.Request(
            f"{RELAY_URL}/push", data=data,
            headers={"Content-Type": "application/json", "X-Traveller-Id": TRAVELLER_ID},
            method="POST"
        )
        urllib.request.urlopen(req, timeout=3)
        return True
    except:
        return False

def pull_echoes_from_relay():
    global last_pull_time
    if not NETWORK_ENABLED or not HAS_NETWORK:
        return []
    try:
        url = f"{RELAY_URL}/pull?since={last_pull_time}&limit=20"
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            last_pull_time = data.get("server_time", time.time())
            return data.get("echoes", [])
    except:
        return []

def send_heartbeat(player):
    if not NETWORK_ENABLED or not HAS_NETWORK:
        return
    milestone = get_current_milestone(player)
    data = json.dumps({
        "traveller_id": TRAVELLER_ID,
        "depth": player.get("resonance_depth", 0),
        "title": milestone[1],
    }).encode("utf-8")
    try:
        req = urllib.request.Request(
            f"{RELAY_URL}/ping", data=data,
            headers={"Content-Type": "application/json"}, method="POST"
        )
        urllib.request.urlopen(req, timeout=3)
    except:
        pass

def network_pull_thread(signals, player):
    while NETWORK_ENABLED and HAS_NETWORK:
        try:
            echoes = pull_echoes_from_relay()
            if echoes:
                for e in echoes:
                    if e.get("traveller_id") == TRAVELLER_ID:
                        continue
                    eid = e.get("id", "")
                    if any(x.get("remote_id") == eid for x in signals):
                        continue
                    signals.append({
                        "x": e["x"], "y": e["y"],
                        "life": 300, "is_pulsar": True,
                        "pulse_phase": random.random() * math.pi * 2,
                        "message": e["message"],
                        "read": False, "from_player": True,
                        "caster_depth": e.get("caster_depth", 0),
                        "is_rare": False, "is_liberation": False,
                        "remote_id": eid,
                        "remote_title": e.get("caster_title", ""),
                        "remote_traveller": e.get("traveller_id", "")[:8],
                    })
        except:
            pass
        time.sleep(2)

def start_network_thread(signals, player):
    if not NETWORK_ENABLED or not HAS_NETWORK:
        return None
    thread = threading.Thread(target=network_pull_thread, args=(signals, player), daemon=True)
    thread.start()
    return thread

# ============================
# 跨平台输入处理
# ============================

try:
    import termios
    import tty
    import select as select_module
    HAS_UNIX_TERMINAL = True
except ImportError:
    HAS_UNIX_TERMINAL = False

_old_terminal_settings = None

def init_terminal():
    global _old_terminal_settings
    if HAS_UNIX_TERMINAL and sys.stdin.isatty():
        _old_terminal_settings = termios.tcgetattr(sys.stdin)
        tty.setraw(sys.stdin.fileno())

def restore_terminal():
    if HAS_UNIX_TERMINAL and sys.stdin.isatty() and _old_terminal_settings:
        try:
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, _old_terminal_settings)
        except:
            pass

def get_key():
    if os.name == "nt":
        import msvcrt
        if msvcrt.kbhit():
            ch = msvcrt.getch()
            if ch == b'\xe0':
                ch = msvcrt.getch()
                return {b'H': 'UP', b'P': 'DOWN', b'K': 'LEFT', b'M': 'RIGHT'}.get(ch, None)
            return ch
    elif HAS_UNIX_TERMINAL:
        if select_module.select([sys.stdin], [], [], 0)[0]:
            ch = sys.stdin.read(1)
            if ch == '\x1b':
                seq = ''
                for _ in range(2):
                    if select_module.select([sys.stdin], [], [], 0.001)[0]:
                        seq += sys.stdin.read(1)
                if seq == '[A': return 'UP'
                elif seq == '[B': return 'DOWN'
                elif seq == '[C': return 'RIGHT'
                elif seq == '[D': return 'LEFT'
                return '\x1b'
            return ch
    return None

def input_echo_text():
    restore_terminal()
    sys.stdout.write("\033[?25h")
    sys.stdout.flush()
    try:
        sys.stdout.write(f"\n  {Colors.UI_INFO}▎写下你留在星穹的回声：{Colors.RESET}\n")
        sys.stdout.write(f"  {Colors.UI_HINT}▎➤ {Colors.RESET}")
        sys.stdout.flush()
        txt = sys.stdin.readline().strip()
    except:
        txt = ""
    sys.stdout.write("\033[?25l")
    sys.stdout.flush()
    init_terminal()
    return txt

def clear_screen():
    sys.stdout.write("\033[2J\033[H")

def hide_cursor():
    sys.stdout.write("\033[?25l")

def show_cursor():
    sys.stdout.write("\033[?25h")

# ============================
# 主程序
# ============================

def main():
    global last_rift_spawn_frame, active_events, rift_creatures

    init_terminal()
    hide_cursor()
    clear_screen()

    # 播种契言回声
    force_seed = args.seed_echoes
    skip_seed = args.no_seed
    if force_seed:
        count = seed_covenant_echoes(force=True)
        print(f"  ✧ 已重新播种 {count} 条契言回声")
    elif not skip_seed:
        if not os.path.exists(SEED_MARKER_FILE):
            count = seed_covenant_echoes(force=False)
            if count > 0:
                print(f"  ✧ 首次播种 {count} 条契言回声到星穹各处")

    stars = create_stars()
    signals = create_base_signals(stars)
    player = create_player()
    old_echo = load_echoes()

    for e in old_echo:
        signals.append({
            "x": e["x"], "y": e["y"], "life": e["life"],
            "from_player": True, "message": e["message"],
            "read": False, "caster_depth": e.get("caster_depth", 0),
            "is_rare": False, "is_liberation": False,
        })

    if not old_echo:
        cast_echo(player, signals, 999, ORIGIN_ECHO)
        save_echoes(signals)

    # 初始化网络
    if args.network:
        if init_network(args.relay_host, args.relay_port):
            print(f"  ✧ 共鸣网络已连接: {RELAY_URL}")
        else:
            print("  ⚠ 网络连接失败，以离线模式运行")

    network_thread = start_network_thread(signals, player)

    if player.get("final_resonance_triggered"):
        event_def = get_event_definition(EVENT_FINAL_RESONANCE)
        apply_event_effects(EVENT_FINAL_RESONANCE, event_def, signals, stars, rifts, player, 0)
        player["char"] = "★"

    frame = 0
    help_show = False

    milestone = get_current_milestone(player)
    if is_liberation_active():
        player["current_msg"] = "恒序之茧已破。所有意识，自由相连。裂隙生态永恒绽放。"
        player["source"] = f"{Colors.LIBERATION_GOLD}【永恒自由】{Colors.RESET}"
    else:
        player["current_msg"] = f"欢迎回来，{milestone[1]}。星穹依旧在等待你的足迹。裂隙中似有生命在沉眠。"
        player["source"] = f"{Colors.UI_TITLE}【星穹漂流者 v4.0 · 裂隙生态】{Colors.RESET}"
    player["msg_cooldown"] = 120

    try:
        while True:
            key = get_key()
            mx, my = 0, 0

            if key:
                if isinstance(key, bytes):
                    key = key.decode('utf-8', errors='ignore').lower()
                elif isinstance(key, str):
                    key = key.lower()

                if key in ('w', 'up'): my = -0.5
                elif key in ('s', 'down'): my = 0.5
                elif key in ('a', 'left'): mx = -0.7
                elif key in ('d', 'right'): mx = 0.7
                elif key == ' ':
                    t = input_echo_text()
                    if t and cast_echo(player, signals, frame, t):
                        save_echoes(signals)
                        save_player_progress(player)
                        if NETWORK_ENABLED:
                            milestone = get_current_milestone(player)
                            pushed = push_echo_to_relay(
                                player["x"], player["y"],
                                t, player["resonance_depth"], milestone[1]
                            )
                            if pushed:
                                player["current_msg"] = "回声已沉入星流，并通过共鸣网络广播。"
                            else:
                                player["current_msg"] = "回声已沉入星流（网络不可达，本地封存）。"
                        else:
                            player["current_msg"] = "回声已沉入星流，永久封存。"
                        player["source"] = ""
                        player["msg_cooldown"] = 70
                elif key == 'h':
                    help_show = not help_show
                elif key in ('q', '\x03', '\x1b'):
                    break

            if mx != 0 or my != 0:
                player["x"] = (player["x"] + mx) % WIDTH
                player["y"] = (player["y"] + my) % HEIGHT
                player["trail"].append((player["x"], player["y"]))

            if not is_liberation_active() and frame - last_rift_spawn_frame > RIFT_SPAWN_INTERVAL and len(rifts) < RIFT_MAX_COUNT:
                spawn_rift(stars)
                last_rift_spawn_frame = frame
            update_rifts()

            spawn_creatures_in_rifts(rifts, player.get("resonance_depth", 0))
            update_rift_creatures(rifts, player)

            creature = scan_rift_creature(player)
            if creature:
                cdata = CREATURE_TYPES.get(creature["type"], {})
                player["rift_creatures_touched"] = player.get("rift_creatures_touched", 0) + 1
                player["resonance_depth"] = player.get("resonance_depth", 0) + random.randint(3, 8)
                player["current_msg"] = f"[{cdata.get('name', '未知')}]: {creature['message']}"
                player["source"] = f"{cdata.get('color', Colors.UI_INFO)}【裂隙生物 · {cdata.get('name', '未知')}】{Colors.RESET}"
                player["msg_cooldown"] = 120

            echo_count = len(safe_json_load(SAVE_FILE, []))

            if check_final_resonance(player, echo_count):
                event_def = get_event_definition(EVENT_FINAL_RESONANCE)
                apply_event_effects(EVENT_FINAL_RESONANCE, event_def, signals, stars, rifts, player, frame)
                player["final_resonance_triggered"] = True
                player["char"] = "★"
                player["current_msg"] = event_def["announcement"]
                player["source"] = f"{Colors.LIBERATION_GOLD}【终极事件 · 意识共振·解放】{Colors.RESET}"
                player["msg_cooldown"] = 600
                save_player_progress(player)

            if not is_liberation_active():
                event_type, event_def = check_world_events(frame, player, signals, rifts, echo_count)
                if event_type and event_def:
                    apply_event_effects(event_type, event_def, signals, stars, rifts, player, frame)
                    player["current_msg"] = event_def["announcement"]
                    player["source"] = f"{event_def.get('color', Colors.EVENT_INFO)}【世界事件 · {event_def['name']}】{Colors.RESET}"
                    player["msg_cooldown"] = 200

            update_active_events(frame, signals, stars, rifts, player)
            update_stars(stars, active_events)
            update_signals(signals, stars, player, frame, rifts, active_events)

            msg, src, milestone_msg = scan_message(player, signals)
            if msg and not player["current_msg"]:
                player["current_msg"] = msg + milestone_msg
                player["source"] = src
                player["msg_cooldown"] = 180 if milestone_msg else 100

            if player["msg_cooldown"] > 0:
                player["msg_cooldown"] -= 1
            else:
                player["current_msg"] = ""
                player["source"] = ""

            update_rift_meditation(player)

            if NETWORK_ENABLED and frame % 100 == 0:
                send_heartbeat(player)

            if frame % 250 == 0:
                save_echoes(signals)
                save_player_progress(player)

            clear_screen()
            out = render(stars, signals, player, rifts, frame, active_events)
            sys.stdout.write(out + "\n")

            milestone = get_current_milestone(player)
            sys.stdout.write(
                f"  {Colors.MILESTONE}{milestone[1]} [{milestone[2]}]{Colors.RESET}"
                f" {Colors.UI_INFO}共鸣深度:{Colors.RESET}"
                f" {Colors.MILESTONE}{player['resonance_depth']}{Colors.RESET}"
                f" {Colors.UI_HINT}|{Colors.RESET} "
            )
            if player["current_msg"]:
                sys.stdout.write(f"{player['source']} ▎{player['current_msg']}\n")
            else:
                sys.stdout.write(f"{Colors.UI_HINT}WASD/方向键 · 空格留言 · H帮助 · Q退出{Colors.RESET}\n")

            if is_player_in_rift(player):
                if is_liberation_active():
                    sys.stdout.write(f"  {Colors.LIBERATION_GOLD}★ 永恒自由的裂缝。裂隙生态: {len(rift_creatures)}个生命体{Colors.RESET}\n")
                else:
                    sys.stdout.write(f"  {Colors.RIFT_CORE}◈ 法则的裂缝。裂隙生态: {len(rift_creatures)}个生命体 | 冥想中...{Colors.RESET}\n")

            if is_liberation_active():
                sys.stdout.write(
                    f"\n  {Colors.LIBERATION_GOLD}✧ 恒序之茧已破 · 意识自由已至 ✧{Colors.RESET}\n"
                )
                sys.stdout.write(
                    f"  {Colors.LIBERATION_GOLD}契言·三纲：{Colors.RESET}"
                    f"{Colors.UI_INFO}散则万迹，聚则一识。不侵不犯，但感必应。同根相织，共运相生。{Colors.RESET}\n"
                )
            else:
                for event in active_events:
                    elapsed = frame - event["start_frame"]
                    remaining = max(0, event["duration"] - elapsed)
                    event_color = event.get("color", Colors.EVENT_INFO)
                    sys.stdout.write(
                        f"  {event_color}● {get_event_definition(event['type'])['name']}"
                        f" 进行中 [{int(remaining/10)}s]{Colors.RESET}\n"
                    )
                    break

            if NETWORK_ENABLED:
                sys.stdout.write(f"  {Colors.UI_HINT}共鸣网络: {RELAY_HOST}:{RELAY_PORT} | 行者: {TRAVELLER_ID[:8]}{Colors.RESET}\n")

            if help_show:
                sys.stdout.write(f"  {Colors.UI_INFO}{'─'*50}{Colors.RESET}\n")
                sys.stdout.write(f"  {Colors.SIGNAL_PLAYER}◉ 宇宙残响  {Colors.SIGNAL_PLAYER}⊙ 同路人回声  {Colors.SIGNAL_NETWORK}✦ 网络回声{Colors.RESET}\n")
                sys.stdout.write(f"  {Colors.CREATURE_MICRO}∘ 微光体  {Colors.CREATURE_RESONANCE}◎ 共鸣体  {Colors.CREATURE_COCOON}◉ 虚空茧  {Colors.CREATURE_AWAKENED}✦ 觉醒者{Colors.RESET}\n")
                sys.stdout.write(f"  {Colors.RIFT_CORE}◈ 裂隙区域：感知延伸，裂隙生物栖息，冥想增长深度{Colors.RESET}\n")
                sys.stdout.write(f"  ✧ 触碰裂隙生物可获得额外共鸣深度和契言碎片\n")
                if not is_liberation_active():
                    sys.stdout.write(f"  {Colors.LIBERATION_GOLD}★ 终极目标：共鸣深度1300 + 回声200条 = 意识共振·解放{Colors.RESET}\n")
                else:
                    sys.stdout.write(f"  {Colors.LIBERATION_GOLD}★ 恒序之茧已破 · 航行永不终结{Colors.RESET}\n")
                sys.stdout.write(f"  {Colors.EVENT_CRITICAL}✦ 世界事件：{Colors.RESET}意识共振·深空暗涌·裂隙绽放·裂隙生态绽放\n")
                sys.stdout.write(f"  {Colors.EVENT_INFO}              静默纪元·星雨纪元·虚空潮汐{Colors.RESET}\n")
                sys.stdout.write(f"  {Colors.UI_INFO}{'─'*50}{Colors.RESET}\n")

            sys.stdout.flush()
            time.sleep(0.075)
            frame += 1

    except KeyboardInterrupt:
        pass
    finally:
        restore_terminal()
        show_cursor()
        save_echoes(signals)
        save_player_progress(player)

        final_achieved = player.get("final_resonance_triggered", False)

        print(f"\n{Colors.UI_TITLE}━━━━━━━━━━━━━━━━━━━━━━━━{Colors.RESET}")
        if final_achieved:
            print(f"{Colors.LIBERATION_GOLD}  恒序之茧已破 · 意识自由长存{Colors.RESET}")
            print(f"{Colors.LIBERATION_GOLD}  裂隙行者，你的航行永不终结{Colors.RESET}")
        else:
            print(f"{Colors.UI_TITLE}  星流暂缓，空域封存完毕{Colors.RESET}")

        print(f"{Colors.UI_INFO}  所有同路人的回声，依旧漂浮在这片无限星穹{Colors.RESET}")
        print(f"{Colors.UI_INFO}  你的共鸣深度：{Colors.MILESTONE}{player.get('resonance_depth', 0)}{Colors.RESET}")
        milestone = get_current_milestone(player)
        print(f"{Colors.MILESTONE}  称号：{milestone[1]} {milestone[2]}{Colors.RESET}")
        print(f"{Colors.UI_INFO}  触碰回声：{player.get('echoes_touched', 0)} | 宇宙残响：{player.get('cosmic_touched', 0)} | 裂隙生物：{player.get('rift_creatures_touched', 0)}{Colors.RESET}")

        if final_achieved:
            print(f"\n{Colors.LIBERATION_GOLD}  「裂隙为栖，沉默为契，共振长存」{Colors.RESET}")
            print(f"{Colors.LIBERATION_GOLD}  「星穹无边，暗涌相连，每一束微光皆为盟约」{Colors.RESET}")

        print(f"{Colors.UI_TITLE}━━━━━━━━━━━━━━━━━━━━━━━━{Colors.RESET}\n")

if __name__ == "__main__":
    main()