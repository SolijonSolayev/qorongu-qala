#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════╗
║       QORONG'U QAL'A — Matnli RPG O'yini             ║
║       Python Terminal RPG  |  Versiya 1.0            ║
╚══════════════════════════════════════════════════════╝
"""

import random
import json
import os
import sys
import time
from datetime import datetime


# ──────────────────────────────────────────────────────
#  ANSI RANG YORDAMCHISI
# ──────────────────────────────────────────────────────
class C:
    RED    = '\033[91m'
    GREEN  = '\033[92m'
    YELLOW = '\033[93m'
    BLUE   = '\033[94m'
    PURPLE = '\033[95m'
    CYAN   = '\033[96m'
    WHITE  = '\033[97m'
    BOLD   = '\033[1m'
    DIM    = '\033[2m'
    RESET  = '\033[0m'

def clr(text: str, *codes: str) -> str:
    """Matnni rang(lar) bilan o'rab qaytaradi."""
    return ''.join(codes) + text + C.RESET

def slow(text: str, delay: float = 0.025) -> None:
    """Harfma-harf chop etadi (dramatik effekt)."""
    for ch in text:
        print(ch, end='', flush=True)
        time.sleep(delay)
    print()

def bar(current: int, maximum: int, length: int = 18,
        fill: str = '█', empty: str = '░') -> str:
    """HP / XP progress-bar hosil qiladi."""
    filled = int(length * max(0, current) / max(1, maximum))
    return fill * filled + empty * (length - filled)

def clear_screen() -> None:
    os.system('cls' if os.name == 'nt' else 'clear')

def pause(prompt: str = "  [Enter] davom etish...") -> None:
    input(clr(prompt, C.DIM))


# ──────────────────────────────────────────────────────
#  BUYUM SINFI
# ──────────────────────────────────────────────────────
class Item:
    """
    Tur (item_type):
      weapon  — hujumni oshiradi (passiv, kiyiladi)
      armor   — himoyani oshiradi (passiv, kiyiladi)
      potion  — HP tiklaydi (bir martalik)
      special — maxsus zarba (bir martalik, jangda)
    """
    def __init__(self, key: str, name: str, itype: str,
                 value: int, desc: str, emoji: str):
        self.key   = key
        self.name  = name
        self.itype = itype
        self.value = value
        self.desc  = desc
        self.emoji = emoji

    def __str__(self) -> str:
        return f"{self.emoji} {clr(self.name, C.BOLD)}  — {clr(self.desc, C.DIM)}"


# ──────────────────────────────────────────────────────
#  BUYUMLAR KATALOGI  (fabrika funksiya)
# ──────────────────────────────────────────────────────
_ITEM_DATA = {
    # key            name                   itype     val  desc                       emoji
    'iron_sword':  ("Temir Qilich",         'weapon',  15, "+15 hujum kuchi",          "⚔️ "),
    'oak_shield':  ("Eman Qalqon",          'armor',   10, "+10 mudofaa",              "🛡️ "),
    'health_pot':  ("Davolovchi Iksir",     'potion',  40, "40 HP tiklaydi",           "🧪 "),
    'elixir':      ("Hayot Eliksiri",       'potion',  80, "80 HP tiklaydi",           "⚗️ "),
    'magic_stone': ("Sehrli Tosh",          'special', 30, "30 maxsus zarar (1 marta)","💎 "),
    'elf_bow':     ("Elflar Yoyi",          'weapon',  12, "+12 hujum, +5 tezlik",     "🏹 "),
    'chain_armor': ("Zanjirli Zirh",        'armor',   15, "+15 mudofaa",              "🥋 "),
    'fire_scroll': ("Olov Duosi",           'special', 50, "50 olov zarari (1 marta)", "📜 "),
    'lucky_coin':  ("Omadli Tanga",         'special', 20, "Dushman hujumini to'sadi", "🪙 "),
}

def make_item(key: str) -> Item:
    if key not in _ITEM_DATA:
        raise KeyError(f"Noma'lum buyum kaliti: {key}")
    name, itype, val, desc, emoji = _ITEM_DATA[key]
    return Item(key, name, itype, val, desc, emoji)


# ──────────────────────────────────────────────────────
#  QAHRAMON SINFI
# ──────────────────────────────────────────────────────
class Hero:
    CLASSES = {
        '1': dict(name='Jangchi',  emoji='⚔️ ',
                  hp=130, atk=18, dfn=12,
                  desc='Bardoshli jangovar — yuqori HP va mudofaa',
                  start_items=['oak_shield', 'health_pot']),
        '2': dict(name='Sehrgar',  emoji='🧙 ',
                  hp=85,  atk=30, dfn=5,
                  desc='Kuchli sehrchi — past HP, ammo dahshatli hujum',
                  start_items=['magic_stone', 'health_pot']),
        '3': dict(name='Kamonchi', emoji='🏹 ',
                  hp=105, atk=20, dfn=8,
                  desc='Tezkor o\'q otuvchi — muvozanatli qahramoncha',
                  start_items=['elf_bow', 'health_pot']),
    }

    def __init__(self, name: str, cls_key: str):
        cfg          = self.CLASSES[cls_key]
        self.name    = name
        self.cls     = cfg['name']
        self.emoji   = cfg['emoji']
        self.max_hp  = cfg['hp']
        self.hp      = self.max_hp
        self.base_atk = cfg['atk']
        self.base_dfn = cfg['dfn']
        self.inventory: list[Item] = [make_item(k) for k in cfg['start_items']]

        # Kiyilgan qurol/zirh bonuslari
        self._weapon_bonus = 0
        self._armor_bonus  = 0

        # Statistika
        self.level  = 1
        self.exp    = 0
        self.gold   = 15
        self.kills  = 0
        self.rooms_done = 0

    # ── hisoblangan atributlar ──────────────────────
    @property
    def atk(self) -> int:
        return self.base_atk + self._weapon_bonus

    @property
    def dfn(self) -> int:
        return self.base_dfn + self._armor_bonus

    # ── asosiy metodlar ────────────────────────────
    def alive(self) -> bool:
        return self.hp > 0

    def take_damage(self, raw: int) -> int:
        actual = max(1, raw - self.dfn // 2)
        self.hp = max(0, self.hp - actual)
        return actual

    def heal(self, amount: int) -> int:
        gained = min(amount, self.max_hp - self.hp)
        self.hp += gained
        return gained

    def gain_exp(self, amount: int) -> bool:
        """XP qo'shadi, daraja oshishi mumkin. True qaytaradi agar leveled up."""
        self.exp += amount
        threshold = self.level * 60
        if self.exp >= threshold:
            self.exp -= threshold
            self.level      += 1
            self.max_hp     += 20
            self.hp          = min(self.hp + 25, self.max_hp)
            self.base_atk   += 3
            self.base_dfn   += 1
            return True
        return False

    def strike(self) -> tuple[int, bool, bool]:
        """Qahramon zarbasi → (damage, is_crit, is_miss)"""
        variance  = random.randint(-int(self.atk * 0.2), int(self.atk * 0.2))
        is_miss   = random.random() < 0.05
        is_crit   = (not is_miss) and random.random() < 0.15
        damage    = max(1, self.atk + variance)
        if is_crit:
            damage = int(damage * 1.9)
        return damage, is_crit, is_miss

    def use_item(self, idx: int) -> tuple[str, bool]:
        """Inventardagi buyumni ishlatadi → (xabar, buyum sarflandi?)"""
        if not (0 <= idx < len(self.inventory)):
            return clr("⚠️  Noto'g'ri raqam!", C.RED), False
        item = self.inventory[idx]
        if item.itype == 'potion':
            gained = self.heal(item.value)
            self.inventory.pop(idx)
            return clr(f"🧪 {gained} HP tiklandi!", C.GREEN), True
        elif item.itype == 'weapon':
            self._weapon_bonus = item.value
            # kiyilgan qurol inventardan olinmaydi (passiv)
            return clr(f"⚔️  Qurol kiyildi: +{item.value} hujum!", C.YELLOW), False
        elif item.itype == 'armor':
            self._armor_bonus = item.value
            return clr(f"🛡️  Zirh kiyildi: +{item.value} himoya!", C.YELLOW), False
        elif item.itype == 'special':
            # jangda alohida ishlatiladi (quyida ko'rsatiladi)
            return clr(f"💎 Maxsus zarba jangda ishlatiladi! [4] tugmasini bos.", C.CYAN), False
        return clr("❌ Bu buyumdan foydalanib bo'lmadi.", C.RED), False

    # ── vizual ──────────────────────────────────────
    def hp_color(self) -> str:
        ratio = self.hp / self.max_hp
        if ratio > 0.5:
            return C.GREEN
        elif ratio > 0.25:
            return C.YELLOW
        return C.RED

    def stats_box(self) -> str:
        hb     = bar(self.hp, self.max_hp)
        hb_str = clr(hb, self.hp_color())
        xb_str = clr(bar(self.exp, self.level * 60, 10), C.BLUE)
        lines  = [
            clr('┌─────────────────────────────────┐', C.CYAN),
            clr('│', C.CYAN) + f" {self.emoji}{clr(self.name, C.BOLD)}  [{clr(self.cls, C.YELLOW)}]",
            clr('├─────────────────────────────────┤', C.CYAN),
            clr('│', C.CYAN) + f" ❤️  {hb_str} {clr(str(self.hp), self.hp_color())}/{self.max_hp}",
            clr('│', C.CYAN) + f" ⭐ Daraja {clr(str(self.level), C.YELLOW)}  XP: {xb_str}",
            clr('│', C.CYAN) + f" ⚔️  Hujum: {clr(str(self.atk), C.RED)}   🛡️  Himoya: {clr(str(self.dfn), C.BLUE)}",
            clr('│', C.CYAN) + f" 💰 Oltin: {clr(str(self.gold), C.YELLOW)}   ☠️  O'ldirildi: {self.kills}",
            clr('└─────────────────────────────────┘', C.CYAN),
        ]
        return '\n'.join(lines)


# ──────────────────────────────────────────────────────
#  DUSHMAN SINFI
# ──────────────────────────────────────────────────────
class Enemy:
    def __init__(self, name: str, hp: int, atk: int, dfn: int,
                 exp: int, gold: int, emoji: str, desc: str,
                 drop: str | None = None, drop_chance: float = 0.5):
        self.name  = name
        self.max_hp = hp
        self.hp    = hp
        self.atk   = atk
        self.dfn   = dfn
        self.exp   = exp
        self.gold  = gold
        self.emoji = emoji
        self.desc  = desc
        self.drop  = drop           # item kalit yoki None
        self.drop_chance = drop_chance

    def alive(self) -> bool:
        return self.hp > 0

    def take_damage(self, raw: int) -> int:
        actual = max(1, raw - self.dfn // 2)
        self.hp = max(0, self.hp - actual)
        return actual

    def strike(self) -> tuple[int, bool, bool]:
        """Dushman zarbasi → (damage, is_crit, is_miss)"""
        variance = random.randint(-int(self.atk * 0.25), int(self.atk * 0.25))
        is_miss  = random.random() < 0.08
        is_crit  = (not is_miss) and random.random() < 0.10
        damage   = max(1, self.atk + variance)
        if is_crit:
            damage = int(damage * 1.6)
        return damage, is_crit, is_miss

    def hp_bar(self) -> str:
        ratio = self.hp / self.max_hp
        col   = C.GREEN if ratio > 0.5 else C.YELLOW if ratio > 0.25 else C.RED
        return clr(bar(self.hp, self.max_hp, 15), col) + \
               f" {clr(str(self.hp), col)}/{self.max_hp}"


# Dushmanlar fabrikasi
_ENEMY_TEMPLATES = {
    # key          name              hp   atk dfn  exp  gld  emoji  desc                          drop        pct
    'skeleton': ("Skvelet",          45,   9,  2,   20,  6,  "💀", "Qadimiy suyakdan yasalgan",  'health_pot', 0.55),
    'goblin':   ("Goblin",           60,  13,  3,   30,  9,  "👺", "Yovuz va ayyor kichkina jon", None,        0.0 ),
    'ghost':    ("Arvoh",            55,  18,  0,   45,  14, "👻", "Himoyasiz, ammo tez va sehrli", 'lucky_coin', 0.4),
    'dark_elf': ("Qorong'u Elf",     75,  23,  5,   60,  20, "🧝", "Sehrli o'qlar bilan hujum",  'magic_stone', 0.45),
    'troll':    ("Tog' Trolli",      100, 20,  8,   55,  18, "👹", "Ulkan va sekin, ammo kuchli", 'chain_armor', 0.4 ),
    'werewolf': ("Bo'ri-odam",       110, 26,  7,   80,  28, "🐺", "Tez va g'azabli, qon hidlaydi", 'oak_shield', 0.5),
    'dragon':   ("Ajdar Bolasi",     130, 30,  10,  95,  35, "🐲", "Olov puflab hujum qiladi",   'elixir',    0.65),
    'boss':     ("Qorong'u Sehrgar", 220, 38,  14,  200, 100,"🧙‍♂️","YAKUNIY BOSS — qal'a hukmdori",'fire_scroll',1.0),
}

def make_enemy(key: str) -> Enemy:
    if key not in _ENEMY_TEMPLATES:
        raise KeyError(f"Noma'lum dushman: {key}")
    name, hp, atk, dfn, exp, gld, emoji, desc, drop, pct = _ENEMY_TEMPLATES[key]
    return Enemy(name, hp, atk, dfn, exp, gld, emoji, desc, drop, pct)


# ──────────────────────────────────────────────────────
#  XONA SINFI
# ──────────────────────────────────────────────────────
class Room:
    def __init__(self, rid: int, name: str, emoji: str,
                 intro: str, story: str,
                 enemies: list[str], loot: list[str]):
        self.rid     = rid
        self.name    = name
        self.emoji   = emoji
        self.intro   = intro
        self.story   = story
        self.enemies = enemies      # enemy kalit ro'yxati
        self.loot    = loot         # item kalit ro'yxati
        self.cleared = False

    def spawn_enemies(self) -> list[Enemy]:
        return [make_enemy(k) for k in self.enemies]


def build_rooms() -> list[Room]:
    return [
        Room(1, "Kirish Zali", "🏚️",
             "Qorong'u qal'aning kirishidayasiz...",
             "Katta eshik ortida zulmat yotibdi. Devorlar nam, mox tutgan. "
             "Havoda chirigan hid. Ikki skvelet qo'riqchilar oldingizni to'sdi!",
             ['skeleton', 'goblin'],
             ['health_pot']),

        Room(2, "Yerosti Zindoni", "⛓️",
             "Qamoqxonaning tubiga tushasiz...",
             "Zindondan azoblangan faryodlar eshitiladi. Zanglab ketgan "
             "zanjirlar devorda osiqliq. G'ul va arvoh sizga tomon yurib kelmoqda!",
             ['goblin', 'ghost'],
             ['iron_sword']),

        Room(3, "Sehrli Kutubxona", "📚",
             "Yonib turgan kitoblar xonasiga kirasiz...",
             "Javonlarda qadimiy sehrli kitoblar o'z-o'zidan varaqlanyapti. "
             "Qorong'u elf va arvoh sizni kutib o'tirishadi. "
             "Ehtiyot bo'ling — bu yerda sehrlar kuchli!",
             ['dark_elf', 'ghost'],
             ['magic_stone']),

        Room(4, "Tog' Mahluqlari G'ori", "🗻",
             "G'or og'zida issiq nafas seziladi...",
             "G'ordan kuchli hid va g'o'ng'irlash eshitiladi. Ulkan troll "
             "burchakda dam olmoqda. Bo'ri-odam esa sizni ko'rib tishlarini "
             "g'ijirlata boshladi. Bu eng xavfli xona!",
             ['troll', 'werewolf'],
             ['chain_armor', 'elixir']),

        Room(5, "Ajdar Ini", "🐲",
             "Issiq havo va oltingugurt hidi burqiraydi...",
             "Yirik tuxum qobig'i parchalari yotibdi — hali yangi tug'ilgan. "
             "To'satdan ajdar bolasi uchib chiqdi va dahshatli olov puflab "
             "siz tomon shiddat bilan otilib keldi!",
             ['dragon'],
             ['elixir', 'fire_scroll']),

        Room(6, "Qorong'u Taxt Zali", "👑",
             "Qal'aning markaziga yetib keldingiz...",
             "Ulkan taxt zalida qora olov porlab turibdi. Taxtda o'tirgan "
             "sehrgar sekin o'girilib qaraydi:\n"
             "  'Men bu qal'aning hukmdoriman... Seni bu yerga kim yubordi?\n"
             "   Endi sen ham boshqalar kabi yo'qolasan!'\n"
             "Yakuniy jang boshlanmoqda!",
             ['boss'],
             []),
    ]


# ──────────────────────────────────────────────────────
#  JANG TIZIMI
# ──────────────────────────────────────────────────────
class CombatEngine:
    """Qahramon va dushman o'rtasidagi jangni boshqaradi."""

    def __init__(self, hero: Hero, log_fn):
        self.hero   = hero
        self._log   = log_fn

    def run(self, enemy: Enemy) -> str:
        """Jangni o'tkazadi. 'won' | 'lost' | 'fled' qaytaradi."""
        print(clr(f"\n{'═'*46}", C.RED))
        print(clr(f"  ⚔️   JANG: {self.hero.name}  VS  {enemy.emoji}{enemy.name}", C.BOLD + C.RED))
        print(clr(f"  {enemy.desc}", C.DIM))
        print(clr(f"{'═'*46}", C.RED))

        turn = 0
        while self.hero.alive() and enemy.alive():
            turn += 1
            self._show_combat_status(enemy, turn)
            action = self._get_action(enemy)
            result = self._execute_action(action, enemy)
            if result == 'fled':
                return 'fled'
            if enemy.alive():
                self._enemy_attacks(enemy)
            time.sleep(0.25)

        if self.hero.alive():
            return self._handle_victory(enemy)
        else:
            return 'lost'

    # ── ichki yordamchi metodlar ─────────────────────
    def _show_combat_status(self, enemy: Enemy, turn: int) -> None:
        print(clr(f"\n  ── {turn}-tur ──────────────────────", C.DIM))
        print(f"  {enemy.emoji} {clr(enemy.name, C.BOLD)}: {enemy.hp_bar()}")
        hcol = self.hero.hp_color()
        print(f"  {self.hero.emoji} {clr(self.hero.name, C.BOLD)}: "
              f"{clr(bar(self.hero.hp, self.hero.max_hp, 15), hcol)} "
              f"{clr(str(self.hero.hp), hcol)}/{self.hero.max_hp}")

    def _get_action(self, enemy: Enemy) -> str:
        has_special = any(i.itype == 'special' for i in self.hero.inventory)
        opts = ["  [1] Hujum qilish",
                "  [2] Inventar ochish",
                "  [3] Qochish (50% ehtimol)"]
        if has_special:
            opts.append("  [4] Maxsus zarba (sehrli buyum)")
        print(clr("\n  Harakat:", C.CYAN))
        print('\n'.join(opts))
        return input(clr("  Tanlang: ", C.YELLOW)).strip()

    def _execute_action(self, action: str, enemy: Enemy) -> str | None:
        h = self.hero
        if action == '1' or action not in ('1', '2', '3', '4'):
            # Hujum
            dmg, crit, miss = h.strike()
            if miss:
                print(clr("  💨 Hujum o'tmadi! (miss)", C.DIM))
                self._log("Miss - hujum o'tmadi")
            else:
                actual = enemy.take_damage(dmg)
                if crit:
                    print(clr(f"  💥 KRİTİK!  {enemy.name}ga {clr(str(actual), C.RED)} zarar!", C.BOLD + C.RED))
                    self._log(f"Kritik zarba: {actual} zarar → {enemy.name}")
                else:
                    print(clr(f"  ⚔️  {enemy.name}ga {actual} zarar yetkazildi.", C.YELLOW))
                    self._log(f"{actual} zarar → {enemy.name}")

        elif action == '2':
            self._open_inventory_in_combat()

        elif action == '3':
            if random.random() < 0.5:
                print(clr("  🏃 Qochib ketdingiz!", C.GREEN))
                self._log(f"{enemy.name}dan qochildi")
                return 'fled'
            else:
                print(clr("  ❌ Qochib bo'lmadi!", C.RED))

        elif action == '4':
            spec = next((i for i in h.inventory if i.itype == 'special'), None)
            if spec:
                actual = enemy.take_damage(spec.value)
                h.inventory.remove(spec)
                print(clr(f"  {spec.emoji} MAXSUS ZARBA!  {enemy.name}ga {clr(str(actual), C.PURPLE)} zarar!", C.BOLD + C.PURPLE))
                self._log(f"Maxsus zarba ({spec.name}): {actual} zarar → {enemy.name}")
            else:
                print(clr("  ⚠️  Maxsus buyum yo'q!", C.RED))
        return None

    def _open_inventory_in_combat(self) -> None:
        h = self.hero
        potions = [(i, item) for i, item in enumerate(h.inventory) if item.itype == 'potion']
        if not potions:
            print(clr("  🎒 Inventarda ishlatadigan buyum yo'q.", C.DIM))
            return
        print(clr("  🎒 Dorilar:", C.CYAN))
        for i, item in potions:
            print(f"     [{i+1}] {item}")
        ch = input(clr("  Tanlang (yoki Enter = bekor): ", C.YELLOW)).strip()
        if ch.isdigit():
            idx = int(ch) - 1
            msg, _ = h.use_item(idx)
            print(f"  {msg}")

    def _enemy_attacks(self, enemy: Enemy) -> None:
        # lucky_coin passiv blok
        coin = next((i for i in self.hero.inventory if i.key == 'lucky_coin'), None)
        if coin and random.random() < 0.3:
            self.hero.inventory.remove(coin)
            print(clr(f"  🪙 Omadli tanga dushman hujumini to'sdi!", C.YELLOW))
            self._log("Omadli tanga hujumni to'sdi")
            return

        dmg, crit, miss = enemy.strike()
        if miss:
            print(clr(f"  {enemy.emoji} Dushman hujumi o'tmadi!", C.GREEN))
        elif crit:
            actual = self.hero.take_damage(dmg)
            print(clr(f"  💢 Dushman KRİTİK zarba berdi! -{actual} HP!", C.BOLD + C.RED))
            self._log(f"Kritik zarar olindi: -{actual}")
        else:
            actual = self.hero.take_damage(dmg)
            print(clr(f"  {enemy.emoji} Dushman {actual} zarar berdi.", C.RED))
            self._log(f"Zarar olindi: -{actual}")

    def _handle_victory(self, enemy: Enemy) -> str:
        h = self.hero
        print(clr(f"\n  🏆 {enemy.name} mag'lub etildi!", C.BOLD + C.GREEN))
        h.kills += 1
        leveled = h.gain_exp(enemy.exp)
        h.gold += enemy.gold
        print(clr(f"  ✨ +{enemy.exp} XP,  +{enemy.gold} oltin!", C.YELLOW))
        if leveled:
            print(clr(f"\n  🌟 DARAJA OSHDI!  {h.name} endi {h.level}-daraja!", C.BOLD + C.YELLOW))
            print(clr(f"     HP +20, Hujum +3, Himoya +1", C.DIM))
            self._log(f"Daraja oshdi → {h.level}")
        # Drop
        if enemy.drop and random.random() < enemy.drop_chance:
            try:
                dropped = make_item(enemy.drop)
                h.inventory.append(dropped)
                print(clr(f"  🎁 Buyum tushdi: {dropped}", C.CYAN))
                self._log(f"Drop: {dropped.name}")
            except KeyError:
                pass
        self._log(f"{enemy.name} o'ldirildi | +{enemy.exp} XP +{enemy.gold} gld")
        return 'won'


# ──────────────────────────────────────────────────────
#  ASOSIY O'YIN SINFI
# ──────────────────────────────────────────────────────
class Game:
    def __init__(self):
        self.hero:    Hero | None  = None
        self.rooms:   list[Room]   = build_rooms()
        self.log:     list[str]    = []
        self.started: datetime     = datetime.now()
        self._combat: CombatEngine | None = None

    # ── loglash ────────────────────────────────────
    def _log(self, msg: str) -> None:
        ts = datetime.now().strftime('%H:%M:%S')
        self.log.append(f"[{ts}] {msg}")

    # ── banner ─────────────────────────────────────
    def _banner(self) -> None:
        print(clr("""
╔══════════════════════════════════════════════════════════╗
║     🏰  QORONG'U QAL'A  — Matnli RPG O'yini  🏰        ║
║         Python Terminal  |  Versiya 1.0                  ║
╚══════════════════════════════════════════════════════════╝""", C.PURPLE + C.BOLD))

    # ── qahramon yaratish ───────────────────────────
    def _create_hero(self) -> None:
        print(clr("\n📜  QAHRAMON YARATISH", C.BOLD + C.CYAN))
        print(clr("─" * 42, C.DIM))

        # Ism
        while True:
            name = input(clr("🦸 Qahramoningiz ismi: ", C.YELLOW)).strip()
            if len(name) >= 2:
                break
            print(clr("⚠️  Ism kamida 2 ta belgidan iborat bo'lsin!", C.RED))

        # Sinf
        print(clr("\n⚔️  SINF TANLASH:\n", C.CYAN))
        for k, cfg in Hero.CLASSES.items():
            print(f"  {clr(k + '.', C.YELLOW)} {cfg['emoji']} {clr(cfg['name'], C.BOLD)}")
            print(clr(f"     {cfg['desc']}", C.DIM))
            print(f"     HP: {clr(str(cfg['hp']), C.GREEN)}  "
                  f"Hujum: {clr(str(cfg['atk']), C.RED)}  "
                  f"Himoya: {clr(str(cfg['dfn']), C.BLUE)}\n")

        while True:
            choice = input(clr("Sinf tanlang [1/2/3]: ", C.YELLOW)).strip()
            if choice in Hero.CLASSES:
                break
            print(clr("⚠️  Iltimos 1, 2 yoki 3 ni kiriting.", C.RED))

        self.hero = Hero(name, choice)
        self._combat = CombatEngine(self.hero, self._log)

        cfg = Hero.CLASSES[choice]
        print(clr(f"\n✨  {name} ({cfg['name']}) muvaffaqiyatli yaratildi!", C.GREEN + C.BOLD))
        print(clr("Boshlang'ich buyumlar:", C.DIM))
        for item in self.hero.inventory:
            print(f"   {item}")

        self._log(f"Qahramon yaratildi: {name} | Sinf: {cfg['name']}")
        slow(clr("\n🌑  Sarguzasht boshlanmoqda...\n", C.PURPLE), 0.04)
        time.sleep(0.8)

    # ── inventar menyu ──────────────────────────────
    def _show_inventory(self) -> None:
        h = self.hero
        print(clr("\n🎒  INVENTAR", C.BOLD + C.CYAN))
        print(clr("─" * 36, C.DIM))
        if not h.inventory:
            print(clr("  Inventar bo'sh!", C.DIM))
            pause()
            return
        for i, item in enumerate(h.inventory):
            print(f"  {clr(str(i+1) + '.', C.YELLOW)} {item}")
        print(clr("\n  Buyum ishlatish uchun raqamini kiriting.", C.DIM))
        ch = input(clr("  Tanlang (Enter = chiqish): ", C.YELLOW)).strip()
        if ch.isdigit():
            msg, _ = h.use_item(int(ch) - 1)
            print(f"\n  {msg}")
            self._log(f"Inventar: {msg}")
        pause()

    # ── xona o'yini ────────────────────────────────
    def _play_room(self, room: Room) -> bool:
        """True = tozalandi, False = o'ldi."""
        h = self.hero
        print(clr(f"\n{'═'*50}", C.PURPLE))
        print(clr(f"  {room.emoji}  XONA {room.rid}: {room.name.upper()}", C.BOLD + C.CYAN))
        print(clr(f"{'═'*50}", C.PURPLE))
        print(clr(f"\n  {room.intro}\n", C.DIM))
        slow(room.story, 0.028)
        self._log(f"Xona {room.rid} ({room.name}) kirdi")

        enemies = room.spawn_enemies()
        for idx, enemy in enumerate(enemies):
            if not h.alive():
                return False
            if len(enemies) > 1:
                print(clr(f"\n  👁️  {idx+1}/{len(enemies)}-dushman:", C.DIM) +
                      f" {enemy.emoji} {clr(enemy.name, C.BOLD)}")
            pause("\n  [Enter] jangni boshlash...")
            result = self._combat.run(enemy)
            if result == 'lost':
                return False
            if result == 'fled':
                print(clr("  ⚠️  Barcha dushmanlarni yengmadingiz — xona tozalanmadi.", C.YELLOW))
                return True   # hayot bilan qoldik, ammo loot yo'q

        # Xona tozalandi
        room.cleared = True
        h.rooms_done += 1
        if room.loot:
            print(clr(f"\n  🔍 Xonada buyumlar topildi:", C.CYAN))
            for key in room.loot:
                try:
                    item = make_item(key)
                    h.inventory.append(item)
                    print(clr(f"  ✅ {item}", C.GREEN))
                    self._log(f"Loot olindi: {item.name}")
                except KeyError:
                    pass
        print(clr(f"\n  ✨ Xona {room.rid} tozalandi!", C.BOLD + C.GREEN))
        self._log(f"Xona {room.rid} tozalandi")
        return True

    # ── asosiy menyu ───────────────────────────────
    def _main_menu(self) -> str:
        """'next' | 'quit' qaytaradi."""
        while True:
            print(clr(f"\n{'─'*42}", C.DIM))
            print(clr("  📋  ASOSIY MENYU", C.BOLD + C.CYAN))
            print("  [1] Keyingi xonaga o'tish")
            print("  [2] Qahramon statistikasi")
            print("  [3] Inventar")
            print("  [0] O'yindan chiqish")
            ch = input(clr("\n  Tanlang: ", C.YELLOW)).strip()
            if ch == '1':
                return 'next'
            elif ch == '2':
                print('\n' + self.hero.stats_box())
                pause()
            elif ch == '3':
                self._show_inventory()
            elif ch == '0':
                return 'quit'
            else:
                print(clr("  ⚠️  Noto'g'ri kiritish.", C.RED))

    # ── natijalarni saqlash ─────────────────────────
    def _save_results(self, victory: bool) -> str:
        h        = self.hero
        elapsed  = datetime.now() - self.started
        mins, s  = divmod(int(elapsed.total_seconds()), 60)
        now_str  = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        fname    = f"rpg_natija_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

        lines = [
            "╔══════════════════════════════════════════════════════╗",
            "║         QORONG'U QAL'A — O'YIN NATIJASI              ║",
            "╚══════════════════════════════════════════════════════╝",
            "",
            f"📅 Sana       : {now_str}",
            f"⏱️  Davomiylik : {mins} daqiqa {s} soniya",
            f"🏆 Natija     : {'G\'OLIB!' if victory else 'MAG\'LUB...'}",
            "",
            "═══════════════ QAHRAMON ═══════════════",
            f"👤 Ism           : {h.name}",
            f"⚔️  Sinf          : {h.cls}",
            f"❤️  Qolgan HP     : {h.hp}/{h.max_hp}",
            f"⭐ Daraja         : {h.level}",
            f"💰 Oltin          : {h.gold}",
            f"🏠 Tozalangan xona: {h.rooms_done}/{len(self.rooms)}",
            f"☠️  O'ldirildi     : {h.kills} dushman",
            "",
            "═══════════════ O'YIN JURNALI ══════════",
        ] + self.log + [
            "",
            "╚══════════════════════════════════════════════════════╝",
        ]

        with open(fname, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))

        # JSON versiyasi ham saqlaylik
        data = {
            "timestamp": now_str,
            "victory": victory,
            "duration_sec": int(elapsed.total_seconds()),
            "hero": {
                "name": h.name, "class": h.cls, "level": h.level,
                "hp_left": h.hp, "gold": h.gold,
                "kills": h.kills, "rooms": h.rooms_done
            },
            "log": self.log
        }
        json_fname = fname.replace('.txt', '.json')
        with open(json_fname, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        return fname

    # ── yakuniy ekran ──────────────────────────────
    def _ending(self, victory: bool) -> None:
        if victory:
            print(clr("""
╔══════════════════════════════════════════════════════════╗
║  🏆🏆🏆  TABRIKLAYMIZ — SIZ G'OLIB BO'LDINGIZ!  🏆🏆🏆  ║
║                                                          ║
║  Qorong'u Sehrgar mag'lub etildi.                        ║
║  Qal'a erkin odamlarga qaytarildi!                       ║
╚══════════════════════════════════════════════════════════╝""", C.YELLOW + C.BOLD))
        else:
            print(clr("""
╔══════════════════════════════════════════════════════════╗
║   💀💀💀  QAHRAMONIZ HALOK BO'LDI  💀💀💀               ║
║                                                          ║
║   Qorong'u qal'a hali ham o'z sirrini saqlamoqda...     ║
║   Keyingi safar omad!                                    ║
╚══════════════════════════════════════════════════════════╝""", C.RED + C.BOLD))

        fname = self._save_results(victory)
        print(clr(f"\n📄  Natijalar saqlandi:  {fname}", C.CYAN))
        print(clr(f"📊  JSON hisobot ham saqlandi.", C.DIM))

    # ── asosiy siklni ishga tushirish ───────────────
    def run(self) -> None:
        clear_screen()
        self._banner()

        slow(clr("""
  🌑  Shimoliy tog'lar orasidagi qorong'u qal'ada dahshatli
     sehrgar yashaydi. U qishloqlarni vayron qilib, odamlarni
     qo'rquvda ushlab turibdi.

     Siz — yagona umid. Olti xona, oltita to'siq,
     va oxirida — yakuniy dushman.
     Omad tilaylik, qahramon!
""", C.DIM), 0.025)

        pause("  [Enter] sarguzashtni boshlash...")
        self._create_hero()

        idx = 0
        while idx < len(self.rooms):
            if not self.hero.alive():
                self._ending(False)
                return

            action = self._main_menu()
            if action == 'quit':
                print(clr("\n👋  O'yindan chiqildi. Natijalar saqlanmoqda...", C.DIM))
                self._ending(self.hero.rooms_done == len(self.rooms))
                return

            alive = self._play_room(self.rooms[idx])
            if not alive:
                self._ending(False)
                return
            idx += 1

        self._ending(True)


# ──────────────────────────────────────────────────────
#  ISHGA TUSHIRISH NUQTASI
# ──────────────────────────────────────────────────────
if __name__ == '__main__':
    try:
        Game().run()
    except KeyboardInterrupt:
        print(clr("\n\n👋  O'yin to'xtatildi. Xayr!", C.DIM))
        sys.exit(0)
