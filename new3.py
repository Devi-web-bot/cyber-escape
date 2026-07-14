"""
Run This File
new3.py - Cyber Escape / PlayNLearn (Tkinter single-file)
5 games x 30 levels, 60s timer, level-locking, and a safe save system.
No external libraries required (uses tkinter + json).
"""

import tkinter as tk
from tkinter import messagebox
import random
import json
import os
import time

# ----------------------------
# Config
# ----------------------------
SAVE_FILE = "save_data.json"
MAX_LEVELS = 30
LEVEL_TIME = 60  # seconds per level
WINDOW_SIZE = "1040x680"
BG = "#080f1f"
PANEL = "#151f33"
PANEL_2 = "#26344f"
PANEL_3 = "#0e1729"
ACCENT = "#2dd4bf"
WARN = "#fb7185"
INFO = "#f59e0b"
TEXT = "#f8fafc"
MUTED = "#b8c4d8"
LINE = "#32415f"
SUCCESS_BG = "#123f3a"
LOCKED_BG = "#151a27"
DANGER_BG = "#4c1d2f"
RESET_BG = "#3b2f12"
DISABLED_TEXT = "#718096"
SHADOW = "#050916"
HIGHLIGHT = "#7dd3fc"
GAME_NAMES = ["Quiz", "Pattern", "Memory", "Matching", "Logic"]
GAME_META = {
    "Quiz": {"icon": "QZ", "color": "#38bdf8", "card": "#10243a"},
    "Pattern": {"icon": "PT", "color": "#a78bfa", "card": "#24183b"},
    "Memory": {"icon": "MY", "color": "#34d399", "card": "#112d26"},
    "Matching": {"icon": "MT", "color": "#f472b6", "card": "#32172d"},
    "Logic": {"icon": "LG", "color": "#fbbf24", "card": "#31250d"},
}

# ----------------------------
# SAVE / LOAD with repair
# ----------------------------
def default_save():
    return {
        "best_scores": {game: [None]*MAX_LEVELS for game in ["Quiz","Pattern","Memory","Matching","Logic"]},
        "completed": {game: [False]*MAX_LEVELS for game in ["Quiz","Pattern","Memory","Matching","Logic"]}
    }

def load_save():
    if not os.path.exists(SAVE_FILE):
        s = default_save()
        save_data(s)
        return s
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        data = default_save()
        save_data(data)
        return data
    # repair keys
    base = default_save()
    if "best_scores" not in data or not isinstance(data["best_scores"], dict):
        data["best_scores"] = base["best_scores"]
    if "completed" not in data or not isinstance(data["completed"], dict):
        data["completed"] = base["completed"]
    # ensure games and lengths exist
    for g in base["best_scores"]:
        if g not in data["best_scores"] or not isinstance(data["best_scores"][g], list) or len(data["best_scores"][g])!=MAX_LEVELS:
            data["best_scores"][g] = [None]*MAX_LEVELS
    for g in base["completed"]:
        if g not in data["completed"] or not isinstance(data["completed"][g], list) or len(data["completed"][g])!=MAX_LEVELS:
            data["completed"][g] = [False]*MAX_LEVELS
    save_data(data)
    return data

def save_data(data):
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print("Save failed:", e)

SAVE = load_save()

# helpers
def record_score(game, level_idx, score):
    if score <= 0:
        save_data(SAVE)
        return
    prev = SAVE["best_scores"].get(game, [None]*MAX_LEVELS)[level_idx]
    if prev is None or score > prev:
        SAVE["best_scores"][game][level_idx] = score
    SAVE["completed"][game][level_idx] = True
    save_data(SAVE)

# ----------------------------
# Level content (30 each) - playful / unique
# ----------------------------

# QUIZ: 30 multiple choice questions
QUIZ = [
    {"q":"🔒 Which is the strongest password?", "opts":["password123","P@55w0rd!X9","qwerty","letmein"], "a":1},
    {"q":"🐟 What is phishing?", "opts":["Fishing from a boat","Scamming for credentials","A cooking method","A game"], "a":1},
    {"q":"📧 Strange email asks for login — you:", "opts":["Reply with password","Ignore and report","Click the link","Forward to friends"], "a":1},
    {"q":"🛡 A firewall helps to:", "opts":["Stop fires","Block suspicious connections","Speed internet","Store files"], "a":1},
    {"q":"🔑 A password manager does:", "opts":["Store & encrypt passwords","Publish passwords","Delete accounts","Share credentials"], "a":0},
    {"q":"📶 Public Wi-Fi risk reduced by:", "opts":["Using VPN","Sharing files","Auto-connecting","Saving passwords"], "a":0},
    {"q":"🔍 HTTPS means:", "opts":["Secure connection","High traffic","Faster page","No ads"], "a":0},
    {"q":"📂 Best backup practice:", "opts":["3-2-1 (copies)","Never backup","One USB only","Email backups"], "a":0},
    {"q":"🐛 Malware is:", "opts":["Malicious software","Cute bug","Wallpaper pack","Emoji set"], "a":0},
    {"q":"📞 Caller claims to be tech support — you:", "opts":["Allow remote access","Ask for ID and hang up","Share your password","Install recommended tool"], "a":1},
    {"q":"🧾 Check e-commerce site for:", "opts":["HTTPS & correct domain","Colorful banners","Lots of popups","Autoplay videos"], "a":0},
    {"q":"📲 2FA is good because:", "opts":["Adds an extra authentication step","Slows you down","Costs money","Is optional"], "a":0},
    {"q":"💻 Download apps from:", "opts":["Official store","Random forum","Unknown email","All of above"], "a":0},
    {"q":"🔗 Shortened links may:", "opts":["Hide the destination","Make link longer","Improve SEO","Delete files"], "a":0},
    {"q":"🔧 Software updates often:", "opts":["Fix security bugs","Add viruses","Wipe hard drive","Reduce CPU"], "a":0},
    {"q":"🧊 Cold wallet stores:", "opts":["Offline crypto keys","Frozen money","Passwords","Contacts"], "a":0},
    {"q":"🕵️ Social engineering is:", "opts":["Tricking people for data","Designing websites","Writing software","Cleaning disks"], "a":0},
    {"q":"📱 Limit app permissions to:", "opts":["Only necessary ones","Everything","Camera & mic always","Storage only"], "a":0},
    {"q":"🧹 Clearing browser cache:", "opts":["Helps privacy & fixes display","Breaks OS","Deletes programs","Removes virus"], "a":0},
    {"q":"🛒 Secure shopping needs:", "opts":["HTTPS & reputable seller","Popups & flashy deals","Unknown sellers","Email coupons"], "a":0},
    {"q":"🔍 Spot scam email by:", "opts":["Weird sender & grammar","Perfect grammar","Personalized salutation","Correct domain"], "a":0},
    {"q":"📡 Use VPN when:", "opts":["On public Wi-Fi","At home private network","Never","Only for games"], "a":0},
    {"q":"🧾 Privacy policy shows:", "opts":["How data is used","Your password","Bank PIN","Nothing"], "a":0},
    {"q":"🧪 Scan unknown files with:", "opts":["Antivirus","Notepad","Browser","Calculator"], "a":0},
    {"q":"🧩 Strong password includes:", "opts":["Upper/lower digits symbols","Only name","Only numbers","Only dictionary words"], "a":0},
    {"q":"🖼 Image metadata may leak:", "opts":["Location","File color","Grammar","Nothing"], "a":0},
    {"q":"🎯 Report phishing to:", "opts":["Website/IT & provider","Post on social media","Ignore","Respond"], "a":0},
    {"q":"📤 Share sensitive keys using:", "opts":["Secure channels","Public posts","Chat with strangers","Pastebin"], "a":0},
    {"q":"🔐 When in doubt about a site:", "opts":["Verify domain & contact","Enter info quickly","Share password","Install plugin"], "a":0},
    {"q":"🎓 Educate others by:", "opts":["Explaining safe habits","Sharing passwords","Encouraging risky clicks","Using same password everywhere"], "a":0},
]

# PATTERN: 30 sequences (increasing length)
PATTERN = [
    ["🐶"],
    ["🐶","🐱"],
    ["🐶","🐱","🐭"],
    ["🌞","🌙","⭐"],
    ["🍎","🍌","🍇","🍓"],
    ["🚗","🚲","🛴","🚀","🚢"],
    ["⚽","🏀","🏈","🎾","🏐","🥎"],
    ["🐠","🐬","🐙","🦀","🦈"],
    ["🍔","🍟","🌭","🍕","🥗","🍣"],
    ["🌸","🌼","🌻","🌹","🌺","💐","🌷"],
    ["🐶","🐱","🐭","🐹","🐰","🦊"],
    ["🐍","🐢","🐊","🦎","🦖","🦕"],
    ["🌞","🌙","⭐","☁️","🌈"],
    ["🍎","🍌","🍇","🍓","🍑","🍒"],
    ["🚗","🚲","🛴","🏍","🚙","🚌","🚛"],
    ["⚽","🏀","🏈","🎾","🏐","🥏","🥎","🎳"],
    ["🐠","🐬","🐙","🦀","🦈","🐳","🐟"],
    ["🍔","🍟","🌭","🍕","🥗","🍣","🍱","🍤"],
    ["🌸","🌼","🌻","🌹","🌺","💐","🌷","🪻","🪷"],
    ["🐶","🐱","🐭","🐹","🐰","🦊","🐻","🐼"],
    ["🍉","🍓","🍍","🥝","🍒","🍑","🥭","🍈","🍋"],
    ["🚀","🛸","🛰","🌌","☀️","🌙","⭐","🌍","🪐"],
    ["🎩","👓","👑","🕶","🎓","🧢","🥽","⛑","🎭","🎪"],
    ["🦋","🐝","🐞","🐜","🪲","🕷","🦂","🪳","🐌","🪱"],
    ["🍩","🧁","🍪","🍰","🎂","🥧","🍫","🍬","🍭","🍮"],
    ["🐥","🦆","🦉","🦅","🦜","🦢","🦚","🦩","🐦","🕊","🦃"],
    ["🪐","🌕","🌑","🌍","🌎","🌏","🌒","🌘","☄️","🌔","🌖","🌗"],
    ["🏰","🗿","🛕","🕌","⛪","🏯","🕍","🏛","🏟","🏠","🏡","🏢"],
    ["🍋","🍏","🍎","🍐","🥥","🥑","🌽","🥦","🥕","🍠","🥔","🍅","🥬"],
    ["Alpha","Beta","Gamma","Delta","Sigma","Omega","Nova","Pixel","Cipher","Matrix","Token","Vault","Shield","Beacon"],
]

# MEMORY: lists of paired items (2..12 pairs)
MEMORY = [
    ["🐶","🐶","🐱","🐱"],  # 2 pairs
    ["🍎","🍎","🍌","🍌","🍇","🍇"],
    ["🚗","🚗","🚲","🚲","🛴","🛴","🚌","🚌"],
    ["⚽","⚽","🏀","🏀","🏈","🏈","🎾","🎾","🥎","🥎"],
    ["🐠","🐠","🐳","🐳","🐢","🐢","🦀","🦀","🐙","🐙","🦈","🦈"],
    ["🍔","🍔","🍟","🍟","🍕","🍕","🌭","🌭","🥪","🥪","🥗","🥗"],
    ["🌸","🌸","🌼","🌼","🌻","🌻","🌹","🌹"],
    ["🎩","🎩","👓","👓","👑","👑","🕶","🕶","🥽","🥽"],
    ["🐵","🐵","🦊","🦊","🐯","🐯","🐻","🐻"],
    ["🍉","🍉","🍓","🍓","🍍","🍍","🥝","🥝","🍒","🍒"],
    ["🚀","🚀","🛸","🛸","🛰","🛰","🌌","🌌","☀️","☀️","🌙","🌙"],
    ["🦋","🦋","🐝","🐝","🐞","🐞","🐜","🐜","🪲","🪲","🕷","🕷"],
    ["🎪","🎪","🎭","🎭","🎠","🎠","🎢","🎢","🎉","🎉","🎊","🎊"],
    ["🍩","🍩","🧁","🧁","🍪","🍪","🍰","🍰"],
    ["🐥","🐥","🦆","🦆","🦉","🦉","🦅","🦅","🦜","🦜"],
    ["🪐","🪐","🌕","🌕","🌑","🌑","🌍","🌍","🌎","🌎"],
    ["🏖","🏖","⛱","⛱","🏝","🏝","🏜","🏜"],
    ["🚲","🚲","🛴","🛴","🚗","🚗","🚕","🚕"],
    ["🏆","🏆","🥇","🥇","🥈","🥈","🥉","🥉"],
    ["🍋","🍋","🍏","🍏","🍎","🍎","🍐","🍐"],
    ["🎮","🎮","🎲","🎲","🃏","🃏","♟","♟"],
    ["🧊","🧊","❄️","❄️","☃️","☃️","⛄","⛄"],
    ["🌮","🌮","🌯","🌯","🥙","🥙","🥗","🥗","🍝","🍝"],
    ["🐾","🐾","🦴","🦴","🦷","🦷","🩺","🩺"],
    ["🚦","🚦","🚧","🚧","🚏","🚏","🚨","🚨"],
    ["🦖","🦖","🦕","🦕","🦎","🦎","🐊","🐊"],
    ["📚","📚","📖","📖","📜","📜","📄","📄"],
    ["🖥","🖥","💻","💻","🖨","🖨","🖱","🖱"],
    ["🪄","🪄","🧙‍♂️","🧙‍♂️","🧚‍♀️","🧚‍♀️","👻","👻","🎃","🎃"],
    ["Key","Key","Lock","Lock","Code","Code","Data","Data","Safe","Safe","Alert","Alert"],
]

# MATCHING: conceptual pairs (30 levels)
MATCHING = [
    [("Dog","Bone"),("Cat","Fish"),("Cow","Milk")],
    [("Password","Secret"),("VPN","Secure"),("Encryption","Encode")],
    [("Phishing","Fake Email"),("Malware","Virus"),("Firewall","Protection")],
    [("Spyware","Monitor"),("Ransomware","Money"),("Trojan","Horse")],
    [("2FA","TwoFactor"),("Backup","Restore"),("Patch","Update")],
    [("Auth","Credentials"),("SSID","Network"),("HTTPS","SSL")],
    [("Key","Lock"),("Safe","Vault"),("Guard","Watch")],
    [("USB","Unknown"),("IT","Inspect"),("Trust","Verify")],
    [("Sun","Day"),("Moon","Night"),("Star","Sky")],
    [("Phone","Call"),("Email","Send"),("Chat","Message")],
    [("Map","Route"),("Compass","Direction"),("GPS","Locate")],
    [("Coffee","Cup"),("Tea","Cup"),("Juice","Glass")],
    [("Bird","Nest"),("Fish","Tank"),("Dog","House")],
    [("Teacher","Teach"),("Student","Learn"),("School","Class")],
    [("Key","Lock"),("Password","Account"),("PIN","ATM")],
    [("Cloud","Server"),("Data","Files"),("Sync","Update")],
    [("Monitor","Screen"),("Keyboard","Type"),("Mouse","Click")],
    [("Car","Road"),("Bike","Lane"),("Bus","Stop")],
    [("Hat","Head"),("Shoes","Feet"),("Gloves","Hands")],
    [("Bread","Toast"),("Rice","Bowl"),("Pasta","Plate")],
    [("Camera","Photo"),("Mic","Sound"),("Speaker","Music")],
    [("Book","Read"),("Pen","Write"),("Paper","Fold")],
    [("Tree","Leaves"),("Flower","Petal"),("Grass","Blades")],
    [("Doctor","Heal"),("Nurse","Care"),("Hospital","Ward")],
    [("Laptop","Work"),("Phone","Call"),("Tablet","Swipe")],
    [("Window","Glass"),("Door","Handle"),("Roof","Top")],
    [("River","Water"),("Mountain","Rock"),("Valley","Low")],
    [("Lockdown","StayHome"),("Quarantine","Isolate"),("Vaccine","Protect")],
    [("Planet","Orbit"),("Moon","Tide"),("Sun","Light")],
    [("Code","Run"),("Compile","Build"),("Test","Verify")],
]

# LOGIC: 30 puzzles (MCQ)
LOGIC = [
    {"p":"Alice > Bob, Bob > Charlie. Who's shortest?", "opts":["Alice","Bob","Charlie"], "a":2},
    {"p":"Found USB. Best action?", "opts":["Plug it in","Give to IT","Install it"], "a":1},
    {"p":"Pop-up: 'Your PC infected' - you:", "opts":["Call number","Restart PC","Close browser"], "a":2},
    {"p":"Friend asks for Netflix password. You:", "opts":["Give it","Say no","Change & give"], "a":1},
    {"p":"Odd one out: 🐶 🐱 🚗", "opts":["🐶","🐱","🚗"], "a":2},
    {"p":"2+2=?", "opts":["3","4","5"], "a":1},
    {"p":"Which weighs more: 1kg feathers or 1kg rocks?", "opts":["Feathers","Rocks","Same"], "a":2},
    {"p":"If train leaves 9AM & takes 2h, arrival?", "opts":["10AM","11AM","12PM"], "a":1},
    {"p":"Which helps avoid malware?", "opts":["Install from official store","Download random exe","Open unknown attachments"], "a":0},
    {"p":"Best step after forgetting password?", "opts":["Guess","Use reset link","Delete account"], "a":1},
    {"p":"A stranger asks for login. You:", "opts":["Share","Refuse","Ignore"], "a":1},
    {"p":"Which is a sign of scam email?", "opts":["Weird domain","Perfect grammar","Personalized greeting"], "a":0},
    {"p":"Backup frequency should be:", "opts":["Regular","Never","Once a year"], "a":0},
    {"p":"If colleague left an unlocked PC:", "opts":["Use it","Lock it","Ignore"], "a":1},
    {"p":"Which prevents account reuse?", "opts":["Unique passwords","Same everywhere","Share with friends"], "a":0},
    {"p":"If site requests SSN for quiz:", "opts":["Provide","Don't provide","Ask why"], "a":1},
    {"p":"If device is slow, try:", "opts":["Restart","Install unknown tool","Ignore"], "a":0},
    {"p":"Which tool secures accounts?", "opts":["Password manager","Sticky notes","Public files"], "a":0},
    {"p":"If suspicious attachment arrives:", "opts":["Scan with antivirus","Open immediately","Forward to all"], "a":0},
    {"p":"If you suspect account breach:", "opts":["Change password & enable 2FA","Do nothing","Share password"], "a":0},
    {"p":"If you see fake invoice, you should:", "opts":["Report & delete","Pay it","Call sender"], "a":0},
    {"p":"If you can't access site, try:", "opts":["Check correct domain","Enter random info","Share password"], "a":0},
    {"p":"Which is safe when using public PC?", "opts":["Use incognito & logout","Save password","Install apps"], "a":0},
    {"p":"Which is secure file sharing?", "opts":["Encrypted link","Public paste","Email password"], "a":0},
    {"p":"If you find malware, first:", "opts":["Disconnect from network","Format drive","Share file"], "a":0},
    {"p":"Which protects privacy on phone?", "opts":["Limit app permissions","Enable unknown sources","Auto-allow everything"], "a":0},
    {"p":"If you receive odd SMS with a link:", "opts":["Don't click","Click & login","Reply with info"], "a":0},
    {"p":"If website certificate is invalid:", "opts":["Do not proceed","Enter your card","Ignore"], "a":0},
    {"p":"If offered 'too good to be true' deal:", "opts":["Be cautious","Buy immediately","Share it"], "a":0},
    {"p":"If you're unsure about a file, you should:", "opts":["Scan it","Open it","Share it"], "a":0},
]

# ----------------------------
# Tkinter app UI
# ----------------------------
root = tk.Tk()
root.title("Cyber Escape")
root.geometry(WINDOW_SIZE)
root.minsize(900, 620)
root.config(bg=BG)

try:
    BG_IMAGE = tk.PhotoImage(file="cyber_bg.png")
except Exception:
    BG_IMAGE = None

frames = {}
active_frame_name = None

GAME_INSTRUCTIONS = {
    "Quiz": "Choose the safest cyber-security answer.",
    "Pattern": "Watch the sequence, then repeat it in the correct order.",
    "Memory": "Flip cards and find every matching pair.",
    "Matching": "Reveal two cards and match related words.",
    "Logic": "Solve the puzzle by choosing the best answer.",
}

def lighten(hex_color, amount=18):
    value = hex_color.lstrip("#")
    rgb = [int(value[i:i+2], 16) for i in (0, 2, 4)]
    rgb = [min(255, channel + amount) for channel in rgb]
    return "#" + "".join(f"{channel:02x}" for channel in rgb)

def button(parent, text, command, width=18, bg=PANEL, fg=TEXT, font_size=12, state="normal"):
    btn = tk.Button(
        parent,
        text=text,
        command=command,
        width=width,
        state=state,
        font=("Segoe UI", font_size, "bold"),
        bg=bg,
        fg=fg,
        activebackground=PANEL_2,
        activeforeground=TEXT,
        disabledforeground=DISABLED_TEXT,
        relief="flat",
        bd=0,
        highlightthickness=1,
        highlightbackground=LINE,
        highlightcolor=fg,
        padx=10,
        pady=8,
        cursor="hand2",
    )
    if state != "disabled":
        normal_bg = bg
        hover_bg = lighten(bg, 22)
        btn.bind("<Enter>", lambda _event: btn.config(bg=hover_bg))
        btn.bind("<Leave>", lambda _event: btn.config(bg=normal_bg))
    return btn

def rounded_rect(canvas, x1, y1, x2, y2, radius, **kwargs):
    points = [
        x1 + radius, y1, x2 - radius, y1,
        x2, y1, x2, y1 + radius,
        x2, y2 - radius, x2, y2,
        x2 - radius, y2, x1 + radius, y2,
        x1, y2, x1, y2 - radius,
        x1, y1 + radius, x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)

class RoundedSection(tk.Frame):
    def __init__(self, parent, bg=PANEL, padx=18, pady=16, radius=22):
        super().__init__(parent, bg=parent["bg"] if "bg" in parent.keys() else BG)
        self.panel_bg = bg
        self.radius = radius
        self.padx = padx
        self.pady = pady
        self.canvas = tk.Canvas(self, width=1, height=1, bg=self["bg"], highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=False)
        self.inner = tk.Frame(self.canvas, bg=bg, padx=padx, pady=pady)
        self.window_id = self.canvas.create_window(padx + 4, pady + 4, window=self.inner, anchor="nw")
        self.inner.bind("<Configure>", self._resize_to_content)
        self.canvas.bind("<Configure>", self._draw)

    def _resize_to_content(self, _event=None):
        width = self.inner.winfo_reqwidth() + (self.padx * 2) + 8
        height = self.inner.winfo_reqheight() + (self.pady * 2) + 8
        self.canvas.config(width=max(1, width), height=max(1, height))
        self.configure(height=max(1, height))
        self._draw()

    def _draw(self, _event=None):
        width = max(self.canvas.winfo_width(), self.inner.winfo_reqwidth() + self.padx * 2)
        height = max(self.canvas.winfo_height(), self.inner.winfo_reqheight() + self.pady * 2)
        self.canvas.delete("panel")
        rounded_rect(self.canvas, 2, 4, width - 2, height - 2, self.radius, fill=SHADOW, outline=SHADOW, tags="panel")
        rounded_rect(self.canvas, 1, 1, width - 4, height - 5, self.radius, fill=LINE, outline=LINE, tags="panel")
        rounded_rect(self.canvas, 3, 3, width - 6, height - 7, max(8, self.radius - 3), fill=self.panel_bg, outline=self.panel_bg, tags="panel")
        self.canvas.tag_lower("panel")
        self.canvas.coords(self.window_id, self.padx + 4, self.pady + 4)
        self.canvas.itemconfig(self.window_id, width=max(1, width - (self.padx * 2) - 8))

def section(parent, bg=PANEL, padx=18, pady=16):
    outer = tk.Frame(parent, bg=SHADOW, padx=2, pady=2)
    border = tk.Frame(outer, bg=LINE, padx=1, pady=1)
    border.pack(fill="both", expand=True)
    inner = tk.Frame(border, bg=bg, padx=padx, pady=pady)
    inner.pack(fill="both", expand=True)
    return outer, inner

def progress_bar(parent, value, total, width=360, height=10, bg=PANEL_2, fg=ACCENT):
    canvas = tk.Canvas(parent, width=width, height=height, bg=parent["bg"], highlightthickness=0)
    rounded_rect(canvas, 0, 0, width, height, height // 2, fill=bg, outline=bg)
    fill_width = int(width * (value / total)) if total else 0
    if fill_width:
        rounded_rect(canvas, 0, 0, max(height, fill_width), height, height // 2, fill=fg, outline=fg)
    return canvas

DISPLAY_NAMES = {}

def clean_text(value):
    text = str(value).replace("—", "-").replace("–", "-")
    text = "".join(ch if ord(ch) < 128 else " " for ch in text)
    return " ".join(text.split())

def display_text(value):
    text = clean_text(value)
    if text:
        return text
    if value not in DISPLAY_NAMES:
        DISPLAY_NAMES[value] = f"Tile {len(DISPLAY_NAMES) + 1}"
    return DISPLAY_NAMES[value]

def stat_text(game_name):
    done = sum(1 for item in SAVE["completed"][game_name] if item)
    scores = [score for score in SAVE["best_scores"][game_name] if score is not None]
    best = max(scores) if scores else 0
    return f"{done}/{MAX_LEVELS} cleared   Best: {best}"

def refresh_level_screens():
    for frame in frames.values():
        if hasattr(frame, "create_buttons"):
            frame.create_buttons()

def show_frame(name):
    global active_frame_name
    for frame_name, frame in frames.items():
        if frame_name != name and frame.winfo_ismapped() and hasattr(frame, "on_hide"):
            frame.on_hide()
        frame.pack_forget()
    active_frame_name = name
    if hasattr(frames[name], "on_show"):
        frames[name].on_show()
    frames[name].pack(fill="both", expand=True)

def make_header(frame, title):
    top = tk.Frame(frame, bg=BG)
    top.pack(fill="x", padx=24, pady=(18, 10))
    tk.Label(top, text=title, font=("Segoe UI", 23, "bold"), fg=TEXT, bg=BG).pack(side="left")
    info = tk.Label(top, text="", font=("Segoe UI", 13, "bold"), fg=TEXT, bg=BG)
    info.pack(side="right")
    return info

class MainMenu(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg=BG)
        tk.Frame(self, bg=ACCENT, height=4).pack(fill="x")
        hero_shell, hero = section(self, bg=PANEL_3, padx=16, pady=8)
        hero_shell.pack(fill="x", padx=30, pady=(18, 8))
        text_box = tk.Frame(hero, bg=PANEL_3)
        text_box.pack(fill="x", expand=True)
        tk.Label(text_box, text="CYBER ESCAPE", font=("Segoe UI", 24, "bold"), fg=TEXT, bg=PANEL_3).pack(anchor="center")
        tk.Label(text_box, text="PlayNLearn Mission Console", font=("Segoe UI", 11, "bold"), fg=ACCENT, bg=PANEL_3).pack(anchor="center", pady=(0, 3))
        tk.Label(text_box, text="Choose a challenge, clear levels, and unlock your next cyber mission.",
                 font=("Segoe UI", 9), fg=MUTED, bg=PANEL_3, wraplength=620, justify="center").pack(anchor="center")
        badge_shell, hero_badge = section(hero, bg=PANEL, padx=14, pady=5)
        badge_shell.pack(anchor="center", pady=(7, 0))
        tk.Label(hero_badge, text="150  Total Levels", font=("Segoe UI", 12, "bold"), fg=INFO, bg=PANEL).pack()

        stats_shell, stats_inner = section(self, bg=PANEL_3, padx=14, pady=7)
        stats_shell.pack(fill="x", padx=30, pady=(0, 10))
        self.stats = tk.Label(stats_inner, text="", font=("Segoe UI", 10, "bold"), fg=INFO, bg=PANEL_3)
        self.stats.pack(anchor="w")
        self.progress_holder = tk.Frame(stats_inner, bg=PANEL_3)
        self.progress_holder.pack(anchor="w", pady=(5, 0))

        grid = tk.Frame(self, bg=BG)
        grid.pack(pady=(22, 0))
        game_targets = [("Quiz", "QuizLevelSelect"), ("Pattern", "PatternLevelSelect"),
                        ("Memory", "MemoryLevelSelect"), ("Matching", "MatchingLevelSelect"),
                        ("Logic", "LogicLevelSelect")]
        for index, (txt, frame_name) in enumerate(game_targets):
            meta = GAME_META[txt]
            shell, card = section(grid, bg=meta["card"], padx=12, pady=10)
            shell.grid(row=0, column=index, padx=6, pady=6, sticky="nsew")
            top = tk.Frame(card, bg=meta["card"])
            top.pack(fill="x")
            tk.Label(top, text=meta["icon"], font=("Segoe UI", 10, "bold"), fg=BG, bg=meta["color"], width=4).pack(side="left")
            tk.Label(top, text=txt, font=("Segoe UI", 14, "bold"), fg=TEXT, bg=meta["card"]).pack(side="left", padx=8)
            tk.Label(card, text=GAME_INSTRUCTIONS[txt], font=("Segoe UI", 8), fg=MUTED, bg=meta["card"],
                     wraplength=160, justify="left").pack(anchor="w", pady=6)
            button(card, "Open Levels", lambda f=frame_name: show_frame(f), width=13, bg=meta["color"], fg=BG, font_size=10).pack(anchor="w")

        actions = tk.Frame(self, bg=BG)
        actions.pack(pady=(18, 0))
        button(actions, "Reset Progress", self.reset_progress, width=14, bg=RESET_BG, fg=INFO, font_size=10).pack(side="left", padx=8)
        button(actions, "Exit", master.quit, width=10, bg=DANGER_BG, fg=WARN, font_size=10).pack(side="left", padx=8)

    def on_show(self):
        done = sum(sum(1 for item in SAVE["completed"][game] if item) for game in GAME_NAMES)
        self.stats.config(text=f"Total progress: {done}/{MAX_LEVELS * len(GAME_NAMES)} levels cleared")
        for widget in self.progress_holder.winfo_children():
            widget.destroy()
        progress_bar(self.progress_holder, done, MAX_LEVELS * len(GAME_NAMES), width=300, height=8, fg=ACCENT).pack(anchor="w")

    def reset_progress(self):
        if messagebox.askyesno("Reset", "Reset all progress and best scores?"):
            global SAVE
            SAVE = default_save()
            save_data(SAVE)
            refresh_level_screens()
            self.on_show()
            messagebox.showinfo("Reset", "Progress reset.")

class LevelSelect(tk.Frame):
    def __init__(self, master, game_name):
        super().__init__(master, bg=BG)
        self.game_name = game_name
        self.meta = GAME_META[game_name]
        tk.Frame(self, bg=self.meta["color"], height=4).pack(fill="x")
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=30, pady=(22, 10))
        tk.Label(header, text=self.meta["icon"], font=("Segoe UI", 14, "bold"), fg=BG, bg=self.meta["color"], width=5).pack(side="left", padx=(0, 12))
        tk.Label(header, text=f"{game_name} Levels", font=("Segoe UI", 28, "bold"), fg=TEXT, bg=BG).pack(side="left")
        self.stats = tk.Label(header, text="", font=("Segoe UI", 12, "bold"), fg=INFO, bg=BG)
        self.stats.pack(side="right")
        tk.Label(self, text=GAME_INSTRUCTIONS[game_name], font=("Segoe UI", 13), fg=MUTED, bg=BG).pack(pady=(0, 14))
        self.progress_holder = tk.Frame(self, bg=BG)
        self.progress_holder.pack(pady=(0, 14))
        shell, grid_panel = section(self, bg=PANEL_3, padx=18, pady=18)
        shell.pack()
        self.grid_frame = tk.Frame(grid_panel, bg=PANEL_3)
        self.grid_frame.pack()
        self.create_buttons()
        button(self, "Back", lambda: show_frame("MainMenu"), width=14, fg=INFO).pack(pady=16)

    def on_show(self):
        self.create_buttons()

    def create_buttons(self):
        if not hasattr(self, "grid_frame"):
            return
        self.stats.config(text=stat_text(self.game_name))
        if hasattr(self, "progress_holder"):
            for widget in self.progress_holder.winfo_children():
                widget.destroy()
            done = sum(1 for item in SAVE["completed"][self.game_name] if item)
            progress_bar(self.progress_holder, done, MAX_LEVELS, width=320, fg=self.meta["color"]).pack()
        for w in self.grid_frame.winfo_children():
            w.destroy()
        completed = SAVE["completed"].get(self.game_name, [False] * MAX_LEVELS)
        best_scores = SAVE["best_scores"].get(self.game_name, [None] * MAX_LEVELS)
        for i in range(MAX_LEVELS):
            cleared = completed[i]
            locked = i > 0 and not completed[i - 1]
            label = f"{i + 1:02d}"
            if cleared:
                label += "\nDone"
            elif locked:
                label += "\nLocked"
            else:
                label += "\nPlay"
            if best_scores[i] is not None:
                label += f"\n{best_scores[i]} pts"
            bg = SUCCESS_BG if cleared else (self.meta["card"] if not locked else LOCKED_BG)
            fg = self.meta["color"] if cleared else (TEXT if not locked else DISABLED_TEXT)
            btn = button(self.grid_frame, label, lambda i=i: self.start_level(i), width=8, bg=bg, fg=fg, font_size=9,
                         state="disabled" if locked else "normal")
            btn.grid(row=i // 10, column=i % 10, padx=5, pady=6, ipadx=1, ipady=1)

    def start_level(self, index):
        frame = frames[f"{self.game_name}Game"]
        frame.start_level(index)
        show_frame(f"{self.game_name}Game")

class GameFrame(tk.Frame):
    def __init__(self, master, game_name):
        super().__init__(master, bg=BG)
        self.meta = GAME_META[game_name]
        tk.Frame(self, bg=self.meta["color"], height=4).pack(fill="x")
        self.game_name = game_name
        self.info_label = make_header(self, f"{self.meta['icon']}  {game_name} Mission")
        self.tip_label = tk.Label(self, text=GAME_INSTRUCTIONS[game_name], font=("Segoe UI", 12),
                                  fg=MUTED, bg=BG)
        self.tip_label.pack(pady=(0, 8))
        shell, play_panel = section(self, bg=PANEL_3, padx=22, pady=20)
        shell.pack(expand=True, fill="both", padx=28, pady=(0, 8))
        self.game_area = tk.Frame(play_panel, bg=PANEL_3)
        self.game_area.pack(expand=True, fill="both")
        bottom = tk.Frame(self, bg=BG)
        bottom.pack(pady=12)
        self.pause_btn = button(bottom, "Pause", self.toggle_pause, width=12, bg=RESET_BG, fg=INFO)
        self.pause_btn.pack(side="left", padx=6)
        button(bottom, "Levels", lambda: show_frame(f"{game_name}LevelSelect"), width=12, bg=self.meta["card"], fg=self.meta["color"]).pack(side="left", padx=6)
        button(bottom, "Menu", lambda: show_frame("MainMenu"), width=12, bg=PANEL, fg=TEXT).pack(side="left", padx=6)
        self.timer = LEVEL_TIME
        self.timer_id = None
        self.current_level = 0
        self.finished = False
        self.paused = False
        self.active = False
        self.pending_ids = []

    def schedule(self, delay, callback):
        job_id = self.after(delay, callback)
        self.pending_ids.append(job_id)
        return job_id

    def cancel_pending(self):
        for job_id in self.pending_ids:
            try:
                self.after_cancel(job_id)
            except Exception:
                pass
        self.pending_ids = []

    def on_hide(self):
        self.active = False
        self.cancel_timer()
        self.cancel_pending()

    def begin_level(self, idx):
        self.on_hide()
        self.active = True
        self.finished = False
        self.paused = False
        self.current_level = idx
        self.pause_btn.config(text="Pause", state="normal")
        self.clear_area()
        self.start_timer()

    def start_timer(self):
        self.cancel_timer()
        self.timer = LEVEL_TIME
        self.update_timer()

    def cancel_timer(self):
        if self.timer_id:
            try:
                self.after_cancel(self.timer_id)
            except Exception:
                pass
        self.timer_id = None

    def update_timer(self):
        if not self.active or self.finished:
            return
        best = SAVE["best_scores"][self.game_name][self.current_level]
        best_text = f"Best: {best}" if best is not None else "Best: -"
        self.info_label.config(text=f"Level {self.current_level + 1}   Time: {self.timer}s   {best_text}", fg=self.meta["color"])
        if self.paused:
            self.timer_id = self.after(300, self.update_timer)
            return
        if self.timer <= 0:
            self.time_up()
            return
        self.timer -= 1
        self.timer_id = self.after(1000, self.update_timer)

    def toggle_pause(self):
        if self.finished:
            return
        self.paused = not self.paused
        self.pause_btn.config(text="Resume" if self.paused else "Pause")
        self.info_label.config(text="Paused" if self.paused else f"Time: {self.timer}s", fg=INFO)

    def clear_area(self):
        for w in self.game_area.winfo_children():
            w.destroy()

    def finish_level(self, success, score=0, message=None):
        if self.finished:
            return
        self.finished = True
        self.active = False
        self.cancel_timer()
        self.cancel_pending()
        record_score(self.game_name, self.current_level, score)
        if success:
            SAVE["completed"][self.game_name][self.current_level] = True
            save_data(SAVE)
        refresh_level_screens()
        self.show_result(success, score, message)

    def show_result(self, success, score, message=None):
        self.clear_area()
        title = "Level Cleared!" if success else "Try Again"
        color = self.meta["color"] if success else WARN
        message = message or ("Nice work. The next level is unlocked." if success else "Review the clue and try once more.")
        panel_shell, panel = section(self.game_area, bg=self.meta["card"] if success else PANEL, padx=34, pady=28)
        panel_shell.place(relx=0.5, rely=0.45, anchor="center")
        panel_bg = self.meta["card"] if success else PANEL
        tk.Label(panel, text=title, font=("Segoe UI", 28, "bold"), fg=color, bg=panel_bg).pack(pady=(0, 8))
        tk.Label(panel, text=message, font=("Segoe UI", 13), fg=TEXT, bg=panel_bg, wraplength=520).pack(pady=(0, 12))
        tk.Label(panel, text=f"Score: {score}", font=("Segoe UI", 15, "bold"), fg=INFO, bg=panel_bg).pack(pady=(0, 16))
        actions = tk.Frame(panel, bg=panel_bg)
        actions.pack()
        button(actions, "Retry", lambda: self.start_level(self.current_level), width=12, bg=RESET_BG, fg=INFO).pack(side="left", padx=6)
        if success and self.current_level + 1 < MAX_LEVELS:
            button(actions, "Next Level", lambda: self.start_level(self.current_level + 1), width=14, bg=self.meta["color"], fg=BG).pack(side="left", padx=6)
        button(actions, "Levels", lambda: show_frame(f"{self.game_name}LevelSelect"), width=12, bg=PANEL, fg=TEXT).pack(side="left", padx=6)

    def time_up(self):
        self.info_label.config(text="Time's up!", fg=WARN)
        self.finish_level(False, 0, "Time ran out. Try the level again.")

# ----------------------------
# QUIZ GAME
# ----------------------------
class QuizFrame(GameFrame):
    def __init__(self, master):
        super().__init__(master, "Quiz")

    def start_level(self, idx):
        self.begin_level(idx)
        q = QUIZ[idx]
        prompt_shell, prompt = section(self.game_area, bg=self.meta["card"], padx=22, pady=18)
        prompt_shell.pack(fill="x", padx=18, pady=(8, 20))
        tk.Label(prompt, text=f"Question {idx + 1}", font=("Segoe UI", 11, "bold"), fg=self.meta["color"], bg=self.meta["card"]).pack(anchor="w")
        tk.Label(prompt, text=display_text(q['q']), font=("Segoe UI", 17, "bold"), fg=TEXT, bg=self.meta["card"], wraplength=820, justify="left").pack(anchor="w", pady=(6, 0))
        for i,opt in enumerate(q['opts']):
            button(self.game_area, display_text(opt), lambda i=i: self.check_answer(idx, i), width=58, bg=PANEL, fg=TEXT, font_size=13).pack(pady=6)

    def check_answer(self, qidx, choice):
        if self.paused or self.finished:
            return
        q = QUIZ[qidx]
        if choice == q['a']:
            self.finish_level(True, 10)
        else:
            self.finish_level(False, 0, "That answer was not safe enough. Try again.")

# ----------------------------
# PATTERN GAME (show sequence then click tiles in order)
# ----------------------------
class PatternFrame(GameFrame):
    def __init__(self, master):
        super().__init__(master, "Pattern")
        self.seq = []
        self.player_pos = 0
        self.tiles = []

    def start_level(self, idx):
        self.begin_level(idx)
        self.seq = list(PATTERN[idx])
        self.player_pos = 0
        self.tiles = []
        stage_shell, stage = section(self.game_area, bg=self.meta["card"], padx=24, pady=22)
        stage_shell.pack(pady=(18, 14))
        self.seq_display = tk.Label(stage, text="", font=("Segoe UI", 36, "bold"), fg=TEXT, bg=self.meta["card"], width=16)
        self.seq_display.pack(pady=(0, 8))
        tk.Label(stage, text="Watch carefully...", font=("Segoe UI", 13, "bold"), fg=INFO, bg=self.meta["card"]).pack()
        self.schedule(600, lambda: self.show_step(0))

    def show_step(self, step):
        if not self.active or self.finished:
            return
        if self.paused:
            self.schedule(250, lambda: self.show_step(step))
            return
        if step >= len(self.seq):
            self.seq_display.config(text="")
            self.schedule(300, self.show_tiles)
            return
        self.seq_display.config(text=display_text(self.seq[step]))
        self.schedule(600, lambda: self.show_step(step+1))

    def show_tiles(self):
        if not self.active or self.finished:
            return
        if self.paused:
            self.schedule(250, self.show_tiles)
            return
        tk.Label(self.game_area, text="Now repeat by clicking tiles in order", font=("Segoe UI", 13, "bold"), fg=TEXT, bg=PANEL_3).pack(pady=6)
        tile_frame = tk.Frame(self.game_area, bg=PANEL_3)
        tile_frame.pack(pady=8)
        icons = list(dict.fromkeys(self.seq))
        # add distractors
        pool = [item for sub in PATTERN for item in sub]
        pool = list(set(pool) - set(icons))
        random.shuffle(pool)
        distract = pool[:min(3, len(pool))]
        tiles = icons + distract
        random.shuffle(tiles)
        self.tiles = []
        for i,icon in enumerate(tiles):
            b = button(tile_frame, display_text(icon), lambda ic=icon: self.click_tile(ic), width=9, bg=self.meta["card"], fg=self.meta["color"], font_size=13)
            b.grid(row=i//6, column=i%6, padx=8, pady=8)
            self.tiles.append(b)

    def click_tile(self, icon):
        if self.paused or self.finished:
            return
        expected = self.seq[self.player_pos]
        if icon == expected:
            self.player_pos += 1
            self.info_label.config(text=f"Good: {self.player_pos}/{len(self.seq)}", fg=TEXT)
            if self.player_pos == len(self.seq):
                # success based on sequence length
                score = 5 + len(self.seq)
                self.finish_level(True, score)
        else:
            self.finish_level(False, 0, "The sequence broke. Watch it again and retry.")

# ----------------------------
# MEMORY GAME (card flip matching)
# ----------------------------
class MemoryFrame(GameFrame):
    def __init__(self, master):
        super().__init__(master, "Memory")
        self.cards = []
        self.values = []
        self.flipped = []
        self.matched = set()
        self.lock = False
        self.buttons = {}

    def start_level(self, idx):
        self.begin_level(idx)
        vals = list(MEMORY[idx])
        random.shuffle(vals)
        self.values = vals
        self.flipped = []
        self.matched = set()
        self.lock = False
        self.buttons = {}
        cols = min(8, max(2, int(len(vals)**0.5)))
        frame = tk.Frame(self.game_area, bg=PANEL_3)
        frame.pack(pady=18)
        for i, val in enumerate(vals):
            r,c = divmod(i, cols)
            btn = button(frame, "?", lambda i=i: self.flip_card(i), width=8, bg=self.meta["card"], fg=self.meta["color"], font_size=16)
            btn.grid(row=r, column=c, padx=7, pady=7)
            self.buttons[i] = btn

    def flip_card(self, idx):
        if self.paused or self.finished or self.lock or idx in self.matched or idx in self.flipped:
            return
        btn = self.buttons[idx]
        btn.config(text=display_text(self.values[idx]))
        self.flipped.append(idx)
        if len(self.flipped) == 2:
            self.lock = True
            self.schedule(600, self.check_match)

    def check_match(self):
        if self.finished or len(self.flipped) != 2:
            return
        if self.paused:
            self.schedule(250, self.check_match)
            return
        i1, i2 = self.flipped
        v1, v2 = self.values[i1], self.values[i2]
        if v1 == v2:
            self.matched.add(i1); self.matched.add(i2)
            self.buttons[i1].config(bg=SUCCESS_BG, fg=self.meta["color"], state="disabled")
            self.buttons[i2].config(bg=SUCCESS_BG, fg=self.meta["color"], state="disabled")
            if len(self.matched) == len(self.values):
                self.finish_level(True, len(self.values)//2 * 15)
        else:
            self.buttons[i1].config(text="?")
            self.buttons[i2].config(text="?")
            self.timer = max(0, self.timer-2)
        self.flipped = []
        self.lock = False

# ----------------------------
# MATCHING GAME (conceptual pairs) - click two to match
# ----------------------------
class MatchingFrame(GameFrame):
    def __init__(self, master):
        super().__init__(master, "Matching")
        self.items = []
        self.buttons = {}
        self.selected = []
        self.matched = set()
        self.lock = False

    def start_level(self, idx):
        self.begin_level(idx)
        pairs = MATCHING[idx]
        items = []
        for a,b in pairs:
            items.append(("A",a))
            items.append(("B",b))
        random.shuffle(items)
        self.items = items
        self.selected = []
        self.matched = set()
        self.lock = False
        frame = tk.Frame(self.game_area, bg=PANEL_3)
        frame.pack(pady=18)
        cols = 3
        for i,(_,val) in enumerate(items):
            r,c = divmod(i, cols)
            btn = button(frame, "?", lambda i=i: self.select_card(i), width=19, bg=self.meta["card"], fg=self.meta["color"], font_size=11)
            btn.grid(row=r, column=c, padx=8, pady=8)
            self.buttons[i] = btn

    def select_card(self, idx):
        if self.paused or self.finished or self.lock or idx in self.matched or idx in self.selected:
            return
        self.buttons[idx].config(text=display_text(self.items[idx][1]))
        self.selected.append(idx)
        if len(self.selected) == 2:
            self.lock = True
            self.schedule(600, self.check_pair)

    def check_pair(self):
        if self.finished or len(self.selected) != 2:
            return
        if self.paused:
            self.schedule(250, self.check_pair)
            return
        i1,i2 = self.selected
        v1 = self.items[i1][1]; v2 = self.items[i2][1]
        # check against the current level pairs
        is_pair = any((v1==a and v2==b) or (v1==b and v2==a) for a,b in MATCHING[self.current_level])
        if is_pair:
            self.matched.add(i1); self.matched.add(i2)
            self.buttons[i1].config(bg=SUCCESS_BG, fg=self.meta["color"], state="disabled")
            self.buttons[i2].config(bg=SUCCESS_BG, fg=self.meta["color"], state="disabled")
            if len(self.matched)//2 == len(MATCHING[self.current_level]):
                self.finish_level(True, len(self.matched)//2 * 15)
        else:
            self.buttons[i1].config(text="?")
            self.buttons[i2].config(text="?")
            self.timer = max(0, self.timer-2)
        self.selected = []
        self.lock = False

# ----------------------------
# LOGIC GAME (MCQ)
# ----------------------------
class LogicFrame(GameFrame):
    def __init__(self, master):
        super().__init__(master, "Logic")

    def start_level(self, idx):
        self.begin_level(idx)
        p = LOGIC[idx]
        prompt_shell, prompt = section(self.game_area, bg=self.meta["card"], padx=22, pady=18)
        prompt_shell.pack(fill="x", padx=18, pady=(8, 20))
        tk.Label(prompt, text=f"Puzzle {idx + 1}", font=("Segoe UI", 11, "bold"), fg=self.meta["color"], bg=self.meta["card"]).pack(anchor="w")
        tk.Label(prompt, text=display_text(p['p']), font=("Segoe UI", 17, "bold"), fg=TEXT, bg=self.meta["card"], wraplength=820, justify="left").pack(anchor="w", pady=(6, 0))
        for i,opt in enumerate(p['opts']):
            button(self.game_area, display_text(opt), lambda i=i: self.check_answer(idx, i), width=58, bg=PANEL, fg=TEXT, font_size=13).pack(pady=6)

    def check_answer(self, idx, choice):
        if self.paused or self.finished:
            return
        p = LOGIC[idx]
        if choice == p['a']:
            self.finish_level(True, 10)
        else:
            self.finish_level(False, 0, "That choice does not solve the puzzle. Try again.")

# ----------------------------
# Create frames & wire up
# ----------------------------
frames["MainMenu"] = MainMenu(root)
frames["QuizLevelSelect"] = LevelSelect(root, "Quiz")
frames["PatternLevelSelect"] = LevelSelect(root, "Pattern")
frames["MemoryLevelSelect"] = LevelSelect(root, "Memory")
frames["MatchingLevelSelect"] = LevelSelect(root, "Matching")
frames["LogicLevelSelect"] = LevelSelect(root, "Logic")

frames["QuizGame"] = QuizFrame(root)
frames["PatternGame"] = PatternFrame(root)
frames["MemoryGame"] = MemoryFrame(root)
frames["MatchingGame"] = MatchingFrame(root)
frames["LogicGame"] = LogicFrame(root)

show_frame("MainMenu")

# ----------------------------
# Start mainloop
# ----------------------------
root.mainloop()
