# main.py
# All-in-one Cyber Escape (pygame)
# 5 games: Quiz, Pattern, Memory, Matching, Logic
# 30 levels per game, 30s per level, per-game unlocks, safe save handling

import pygame, sys, os, json, random, time
pygame.init()

# ---------- Window ----------
WIDTH, HEIGHT = 1000, 640
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cyber Escape")
CLOCK = pygame.time.Clock()
FPS = 60

# ---------- Styling ----------
BG = (28, 30, 44)
PANEL = (40, 44, 66)
ACCENT = (102, 255, 102)
WARN = (255, 100, 100)
INFO = (255, 170, 0)
WHITE = (235,235,235)
BLACK = (0,0,0)
GRAY = (140,140,160)

FONT_L = pygame.font.SysFont("Arial", 34, bold=True)
FONT_M = pygame.font.SysFont("Arial", 20)
FONT_S = pygame.font.SysFont("Arial", 16)

# ---------- Save file ----------
SAVE_FILE = "save_data.json"
GAMES = ["Quiz","Pattern","Memory","Matching","Logic"]
LEVELS = 30
LEVEL_TIME = 30  # seconds per level

def default_save():
    return {
        "unlocked": {g: 1 for g in GAMES},     # how many levels unlocked per game (1 means level 1 available)
        "cleared": {g: [0]*LEVELS for g in GAMES}  # 0/1 per level
    }

def load_save():
    if not os.path.exists(SAVE_FILE):
        s = default_save()
        save(s)
        return s
    try:
        with open(SAVE_FILE,"r",encoding="utf-8") as f:
            d = json.load(f)
    except Exception:
        d = default_save()
        save(d)
        return d
    # repair if keys missing
    changed = False
    if "unlocked" not in d or not isinstance(d["unlocked"], dict):
        d["unlocked"] = {g:1 for g in GAMES}; changed = True
    if "cleared" not in d or not isinstance(d["cleared"], dict):
        d["cleared"] = {g:[0]*LEVELS for g in GAMES}; changed = True
    for g in GAMES:
        if g not in d["unlocked"]:
            d["unlocked"][g] = 1; changed = True
        if g not in d["cleared"] or not isinstance(d["cleared"][g], list) or len(d["cleared"][g])!=LEVELS:
            d["cleared"][g] = [0]*LEVELS; changed = True
    if changed:
        save(d)
    return d

def save(data):
    try:
        with open(SAVE_FILE,"w",encoding="utf-8") as f:
            json.dump(data,f,indent=2)
    except Exception as e:
        print("Failed to save:", e)

SAVE = load_save()

def mark_cleared(game, level_idx):
    if SAVE["cleared"][game][level_idx] == 0:
        SAVE["cleared"][game][level_idx] = 1
    # unlock next level (if exists)
    if level_idx+2 <= LEVELS:
        if SAVE["unlocked"][game] < level_idx+2:
            SAVE["unlocked"][game] = level_idx+2
    save(SAVE)

# ---------- UI helpers ----------
def draw_text(surface, text, font, color, pos):
    surface.blit(font.render(text, True, color), pos)

def center_text(surface, text, font, color, y):
    r = font.render(text, True, color)
    surface.blit(r, (WIDTH//2 - r.get_width()//2, y))

class Button:
    def __init__(self, rect, text, onclick, bg=PANEL, fg=WHITE, font=FONT_M):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.onclick = onclick
        self.bg = bg
        self.fg = fg
        self.font = font
        self.hover = False
    def draw(self, surf):
        color = tuple(min(255,c+18) for c in self.bg) if self.hover else self.bg
        pygame.draw.rect(surf, color, self.rect, border_radius=8)
        txt = self.font.render(self.text, True, self.fg)
        surf.blit(txt, txt.get_rect(center=self.rect.center))
    def handle_event(self, ev):
        if ev.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(ev.pos)
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button==1:
            if self.rect.collidepoint(ev.pos):
                self.onclick()

# ---------- Game data ----------
# QUIZ: 30 cybersecurity MCQs
QUIZ = [
 {"q":"What is 'phishing'?", "opts":["Network protocol","Fake messages to steal credentials","A browser extension","An antivirus feature"], "a":1},
 {"q":"Which sign suggests an email is a phishing attempt?", "opts":["Sender domain mismatch & urgent request","Perfect company branding","Very personalized contact","Localized IP"], "a":0},
 {"q":"What does HTTPS provide?", "opts":["Faster speed","Encrypted connection","Free Wi‑Fi","No ads"], "a":1},
 {"q":"What is ransomware?", "opts":["A protective backup","Malware that encrypts files for ransom","A password manager","A scanning tool"], "a":1},
 {"q":"Two-factor authentication (2FA) means:", "opts":["Two passwords","Password plus second verification (code/device)","Logging twice","Double encryption"], "a":1},
 {"q":"Best place to download apps for phone safety:", "opts":["Unknown websites","Official app store","Random torrents","Email attachments"], "a":1},
 {"q":"Firewall purpose is to:", "opts":["Encrypt files","Filter or block dangerous network traffic","Store passwords","Scan for viruses"], "a":1},
 {"q":"What is social engineering?", "opts":["Coding technique","Tricking people to reveal secrets","Network protocol","Encryption method"], "a":1},
 {"q":"If you find a USB in a parking lot, do you:", "opts":["Plug it into your machine","Give it to IT for analysis","Post on social media","Sell it"], "a":1},
 {"q":"Using the same password on many sites is risky because:", "opts":["It's easier to remember","If one site is breached, attackers try it elsewhere","It is recommended","Passwords get stronger"], "a":1},
 {"q":"What is multi-factor authentication (MFA)?", "opts":["Only passwords","Multiple verification forms (something you know/have/are)","Using two devices","A faster login"], "a":1},
 {"q":"Which best protects your privacy on a smartphone?", "opts":["Grant all permissions","Limit app permissions","Install everything","Use default settings always"], "a":1},
 {"q":"What is a 'zero-day' vulnerability?", "opts":["A patched bug","A vendor-known issue","A security flaw unknown to vendor with no patch","A scheduled update"], "a":2},
 {"q":"Which practice defends against brute-force attacks?", "opts":["Short passwords","Account lockouts and rate limiting","Using '123' as password","Storing passwords in plaintext"], "a":1},
 {"q":"What is a Trojan in cybersecurity?", "opts":["A harmless program","Malware disguised as legitimate software","A type of firewall","An encryption tool"], "a":1},
 {"q":"Why use a password manager?", "opts":["To store & generate unique strong passwords","To share passwords publicly","To store images","To remove 2FA"], "a":0},
 {"q":"What does 'patching' software do?", "opts":["Introduces bugs","Fixes security vulnerabilities and bugs","Deletes data","Increases internet speed"], "a":1},
 {"q":"Best practice for backups?", "opts":["3-2-1 (3 copies, 2 media, 1 offsite)","Keep one local copy only","Email backups to self","No backups"], "a":0},
 {"q":"Which is safe when using public Wi‑Fi?", "opts":["Use a VPN","Disable firewall","Share files publicly","Connect without thinking"], "a":0},
 {"q":"If a site asks for more personal info than needed, you should:", "opts":["Provide it to be safe","Verify legitimacy and avoid giving unnecessary data","Assume it's official","Share with friends"], "a":1},
 {"q":"What is DNS spoofing?", "opts":["Redirecting DNS to malicious site","A backup method","A malware scanner","A type of password"], "a":0},
 {"q":"How to inspect a suspicious link safely?", "opts":["Click it immediately","Hover to view full URL or use a link scanner","Reply with credentials","Copy and paste into chat"], "a":1},
 {"q":"What is the purpose of CAPTCHA?", "opts":["To test if user is human","To encrypt messages","To speed downloads","To store cookies"], "a":0},
 {"q":"What should you do after a suspected account breach?", "opts":["Change password, enable 2FA, notify provider","Ignore it","Share credentials","Delete account instantly"], "a":0},
 {"q":"What is social media oversharing risk?", "opts":["No risk","Attackers can use public info for social engineering","Increases privacy","Helps security"], "a":1},
 {"q":"Why verify SSL/TLS padlock before entering card details?", "opts":["It guarantees safety completely","It means encrypted connection to that domain","It's irrelevant","It speeds checkout"], "a":1},
 {"q":"What is spear-phishing?", "opts":["Random spam","Targeted phishing at specific individuals/orgs","A secure email","A firewall feature"], "a":1},
 {"q":"Which is an indicator of a scam website?", "opts":["Misspelled URL and subdomain tricks","Perfect domain matching","Official certificates","Branded content"], "a":0},
 {"q":"How to reduce phishing success in organizations?", "opts":["Train staff, enforce MFA, run simulated phishing","Disable email","Use same password everywhere","Ignore emails"], "a":0},
 {"q":"What is the best way to archive secrets (API keys)?", "opts":["Hardcode in source","Store in a secrets manager or vault","Email them","Commit to git"], "a":1},
]

# Ensure exactly 30
if len(QUIZ) < LEVELS:
    # fill small if necessary (shouldn't happen)
    while len(QUIZ) < LEVELS:
        QUIZ.append({"q":"Placeholder cyber question","opts":["A","B","C","D"],"a":0})
else:
    QUIZ = QUIZ[:LEVELS]

# LOGIC: cybersecurity scenario decision puzzles (30)
LOGIC = [
 {"q":"You receive an email allegedly from IT asking for password to 'fix issues'. You should:", "opts":["Reply with password","Report it to IT and do not provide credentials","Call number in email and give details","Ignore and forward to everyone"], "a":1},
 {"q":"You see suspicious outgoing traffic from your computer at night. First action:", "opts":["Ignore it","Disconnect network and notify security","Reboot and continue work","Share access details"], "a":1},
 {"q":"A vendor asks for a full dataset for debugging. You should:", "opts":["Send whole DB","Provide minimal required data & NDA","Give admin credentials","Send to personal email"], "a":1},
 {"q":"A colleague asks you to sign in with their account to release a job. You should:", "opts":["Use their account","Refuse and request proper access","Share your account instead","Disable security logs"], "a":1},
 {"q":"A software update popup appears from unknown source. Action:", "opts":["Install it","Verify update source and download from vendor site","Ignore if you like it","Forward to colleagues"], "a":1},
 {"q":"You found a USB in office labelled 'bonus'. You should:", "opts":["Plug it in to see","Hand to IT for safe analysis","Take home","Leave in trash"], "a":1},
 {"q":"You get a phone call from 'bank' asking to confirm card details. You should:", "opts":["Provide details","Hang up and call bank using official number","Call back immediately","Text your PIN"], "a":1},
 {"q":"Your cloud console shows resources created you didn't provision. You should:", "opts":["Delete randomly","Investigate, revoke keys, and contact security","Ignore","Share credentials"], "a":1},
 {"q":"To reduce password reuse risk, do:", "opts":["Use one strong password everywhere","Use password manager with unique passwords","Write on sticky notes","Share with friends"], "a":1},
 {"q":"Which is an effective detection control for malware?", "opts":["Antivirus/EDR with monitoring","Disable logging","Turn off firewall","Use unsupported OS"], "a":0},
 {"q":"If backup is encrypted by ransomware, first step:", "opts":["Pay ransom","Isolate systems and restore from known-good backups","Reformat all machines","Share on social media"], "a":1},
 {"q":"Best step to safely validate a suspicious URL:", "opts":["Click it","Hover/inspect and use URL scanners","Copy credentials there","Forward to team"], "a":1},
 {"q":"A coworker uses 'password' as password; what do you do?", "opts":["Use those credentials","Report and help them adopt better password practices","Ignore","Share theirs"], "a":1},
 {"q":"Dev accidentally pushed secret keys to public repo. Immediate action:", "opts":["Ignore","Revoke keys and rotate secrets & remove history","Share publicly","Delete repo"], "a":1},
 {"q":"When asked to store customer PII, you should:", "opts":["Store in plaintext anywhere","Encrypt and restrict access","Email to colleagues","Store on public drive"], "a":1},
 {"q":"Your web app shows certificate errors for users, you should:", "opts":["Tell them to ignore","Investigate cert chain and fix configuration","Ask them to change browser","Disable SSL"], "a":1},
 {"q":"To limit phishing, organization should:", "opts":["Train employees & use email filters & MFA","Disable email","Use one password","Ignore it"], "a":0},
 {"q":"A colleague suggests sharing admin login to save time. You should:", "opts":["Do it","Refuse and request proper role-based access","Share with more people","Use it and hide traces"], "a":1},
 {"q":"Which is best when transferring secrets to vendor?", "opts":["Send by plaintext email","Use secure encrypted channels & least-privilege","Paste to chat","Upload to public file share"], "a":1},
 {"q":"What indicates a compromised account?", "opts":["Login from an unusual country and password change you didn't make","Logging in from your home","Normal activity","Using 2FA"], "a":0},
 {"q":"If you suspect malware on machine, first do:", "opts":["Delete everything","Isolate machine from network & inform security","Continue working","Share credentials"], "a":1},
 {"q":"Which helps protect APIs from abuse?", "opts":["Rate limiting, auth, and monitoring","No logs","Open access","Hardcoded keys"], "a":0},
 {"q":"What to do before disposing old hardware?", "opts":["Throw away","Wipe or crypto-erase drives and follow sanitization procedures","Donate without checking","Sell with data on it"], "a":1},
 {"q":"Which is a safe way to test suspicious attachments?", "opts":["Open directly","Scan on isolated sandbox environment or VM","Forward to others","Upload to public host"], "a":1},
 {"q":"Developers should not store credentials in code; use:", "opts":["Secrets manager or environment variables","Plaintext files in repo","Emails","Shared docs"], "a":0},
 {"q":"When doing incident response, priority is:", "opts":["Cover tracks","Contain and preserve evidence & notify response team","Publicly announce details","Share across social media"], "a":1},
 {"q":"Remote worker requests sensitive data over personal email. You should:", "opts":["Send data","Refuse and use official channels","Send quickly","Share passwords"], "a":1},
 {"q":"Which is a good MFA factor pair?", "opts":["Password + SMS only (no better)","Password + hardware token or authenticator app","Only password","Only username"], "a":1},
]

# ensure 30
if len(LOGIC) < LEVELS:
    while len(LOGIC) < LEVELS:
        LOGIC.append({"q":"Placeholder logic sec question","opts":["A","B","C","D"],"a":0})
else:
    LOGIC = LOGIC[:LEVELS]

# PATTERN: use emoji/text sequences; build 30 varying patterns
PATTERN = []
base_patterns = [
    ["🔒","🔒","⚠️","🔒"],
    ["🎣","🎣","🦠","🎣"],
    ["🛡️","🛡️","🔥","🛡️"],
    ["A","B","A","C"],
    ["X","X","Y","X","Z"]
]
for i in range(LEVELS):
    p = random.choice(base_patterns)
    # increase length gradually
    extra = [random.choice(p) for _ in range(i//6)]
    PATTERN.append(p + extra)

# MEMORY: lists of pair emojis (grow size)
EMOJI_POOL = ["🐶","🐱","🐭","🐹","🐰","🦊","🐻","🐼","🐨","🐯","🍎","🍌","🍇","🍓","🍉","🍍","🍒","🍑","🍔","🍕"]
MEMORY = []
for i in range(LEVELS):
    pairs = 2 + (i//3)  # grows slowly
    chosen = EMOJI_POOL[:pairs]
    arr = []
    for c in chosen:
        arr += [c,c]
    random.shuffle(arr)
    MEMORY.append(arr)

# MATCHING: conceptual pairs (flattened lists)
BASE_MATCH_PAIRS = [
    ("Phishing","Fake Email"),
    ("Malware","Virus"),
    ("Password","Secret"),
    ("VPN","Secure"),
    ("Encryption","Encode"),
    ("Firewall","Protection"),
    ("Ransomware","Money"),
    ("Trojan","Horse"),
    ("2FA","Second Factor"),
]
MATCHING = []
for i in range(LEVELS):
    k = min(len(BASE_MATCH_PAIRS), 2 + i//4)
    sel = BASE_MATCH_PAIRS[:k]
    arr = []
    for a,b in sel:
        arr.append(a); arr.append(b)
    random.shuffle(arr)
    MATCHING.append(arr)

# ---------- Scenes / Scenes manager ----------
SCENE = None
def switch_scene(s):
    global SCENE
    SCENE = s

class SceneBase:
    def handle_event(self, ev): pass
    def update(self): pass
    def draw(self, surf): pass

# ---------- Menu Scene ----------
class MenuScene(SceneBase):
    def __init__(self):
        self.buttons = []
        x = WIDTH//2 - 200; y = 120; hgap = 70
        for i, g in enumerate(GAMES):
            b = Button((x, y + i*hgap, 400, 56), g, onclick=lambda gi=i: switch_scene(LevelSelectScene(GAMES[gi])))
            self.buttons.append(b)
        self.reset_btn = Button((20,HEIGHT-70,140,48),"Reset Progress", onclick=self.reset)
        self.quit_btn = Button((WIDTH-160,HEIGHT-70,140,48),"Quit", onclick=lambda: sys.exit())

    def reset(self):
        if confirm_dialog("Reset progress? This cannot be undone."):
            global SAVE
            SAVE = default_save()
            save(SAVE)

    def handle_event(self, ev):
        for b in self.buttons: b.handle_event(ev)
        self.reset_btn.handle_event(ev)
        self.quit_btn.handle_event(ev)

    def update(self): pass

    def draw(self, surf):
        surf.fill(BG)
        center_text(surf, "🕵️‍♂️ Cyber Escape", FONT_L, ACCENT, 32)
        for b in self.buttons: b.draw(surf)
        self.reset_btn.draw(surf)
        self.quit_btn.draw(surf)
        center_text(surf, f"Save: '{SAVE_FILE}' — unlocked per game shown in level select", FONT_S, GRAY, HEIGHT-40)

# ---------- Level Select Scene ----------
class LevelSelectScene(SceneBase):
    def __init__(self, game_name):
        self.game = game_name
        self.back_btn = Button((20,20,120,44),"Back", onclick=lambda: switch_scene(MenuScene()))
        # create grid of 30 buttons 10x3
        self.buttons = []
        start_x = 60; start_y = 110; gapx = 88; gapy = 60
        for i in range(LEVELS):
            col = i % 10; row = i // 10
            x = start_x + col * gapx; y = start_y + row * gapy
            unlocked = (i < SAVE["unlocked"][self.game])
            label = f"{i+1}" + (" ★" if SAVE["cleared"][self.game][i] else "")
            if unlocked:
                btn = Button((x,y,74,44), label, onclick=lambda idx=i: self.start_level(idx))
            else:
                btn = Button((x,y,74,44), "Locked", onclick=lambda: None, bg=(70,70,90), fg=(180,180,200))
            self.buttons.append(btn)

    def start_level(self, idx):
        if self.game == "Quiz": switch_scene(QuizScene(idx))
        elif self.game == "Pattern": switch_scene(PatternScene(idx))
        elif self.game == "Memory": switch_scene(MemoryScene(idx))
        elif self.game == "Matching": switch_scene(MatchingScene(idx))
        elif self.game == "Logic": switch_scene(LogicScene(idx))

    def handle_event(self, ev):
        for b in self.buttons: b.handle_event(ev)
        self.back_btn.handle_event(ev)
        if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
            switch_scene(MenuScene())

    def draw(self, surf):
        surf.fill(BG)
        draw_text(surf, f"{self.game} — Level Select", FONT_L, ACCENT, (28,28))
        for b in self.buttons: b.draw(surf)
        self.back_btn.draw(surf)

# ---------- Simple confirm dialog (blocking) ----------
def confirm_dialog(msg):
    # basic blocking modal inside pygame loop
    font = FONT_M
    # draw once and wait for y/n
    waiting = True
    response = False
    while waiting:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_y, pygame.K_RETURN):
                    response = True; waiting = False
                elif ev.key in (pygame.K_n, pygame.K_ESCAPE):
                    response = False; waiting = False
            if ev.type == pygame.MOUSEBUTTONDOWN:
                mx,my = ev.pos
                # yes/no positions
                if WIDTH//2 - 80 <= mx <= WIDTH//2 - 20 and HEIGHT//2+40 <= my <= HEIGHT//2+80:
                    response = True; waiting = False
                if WIDTH//2 + 20 <= mx <= WIDTH//2 + 80 and HEIGHT//2+40 <= my <= HEIGHT//2+80:
                    response = False; waiting = False
        WIN.fill(BG)
        center_text(WIN, msg, FONT_M, WHITE, HEIGHT//2 - 20)
        pygame.draw.rect(WIN, PANEL, (WIDTH//2 - 80, HEIGHT//2+40, 60, 40), border_radius=6)
        pygame.draw.rect(WIN, PANEL, (WIDTH//2 + 20, HEIGHT//2+40, 60, 40), border_radius=6)
        draw_text(WIN,"YES",FONT_M,WHITE,(WIDTH//2 - 72, HEIGHT//2+48))
        draw_text(WIN,"NO",FONT_M,WHITE,(WIDTH//2 + 28, HEIGHT//2+48))
        pygame.display.flip()
        CLOCK.tick(FPS)
    return response

# ---------- Transient message scene ----------
class Transient(SceneBase):
    def __init__(self, message, next_scene, duration=0.9):
        self.message = message
        self.next = next_scene
        self.end_time = time.time() + duration
    def update(self):
        if time.time() >= self.end_time:
            switch_scene(self.next)
    def draw(self, surf):
        surf.fill(BG)
        center_text(surf, self.message, FONT_L, ACCENT, HEIGHT//2 - 20)

# ---------- QUIZ SCENE ----------
class QuizScene(SceneBase):
    def __init__(self, level):
        self.game = "Quiz"
        self.level = level
        self.q = QUIZ[level]
        self.start_time = time.time()
        self.opts = []
        self.create_buttons()
    def create_buttons(self):
        self.opts.clear()
        x = 80; y = 180; w = WIDTH-160; h = 56; gap = 12
        for i, opt in enumerate(self.q["opts"]):
            self.opts.append(Button((x, y + i*(h+gap), w, h), opt, onclick=lambda idx=i: self.choose(idx)))
        self.back = Button((20,20,120,44),"Back", onclick=lambda: switch_scene(LevelSelectScene("Quiz")))
    def choose(self, idx):
        correct = self.q["a"]
        if idx == correct:
            mark_cleared(self.game, self.level)
            switch_scene(Transient("Correct! 🎉", LevelSelectScene("Quiz")))
        else:
            switch_scene(Transient("Wrong answer", LevelSelectScene("Quiz")))
    def handle_event(self, ev):
        for b in self.opts: b.handle_event(ev)
        self.back.handle_event(ev)
    def update(self):
        if time.time() - self.start_time > LEVEL_TIME:
            switch_scene(Transient("Time's up!", LevelSelectScene("Quiz")))
    def draw(self, surf):
        surf.fill(BG)
        draw_text(surf, f"Quiz — Level {self.level+1}", FONT_L, ACCENT, (28,28))
        draw_text(surf, f"Time: {max(0, LEVEL_TIME - int(time.time()-self.start_time))}s", FONT_M, INFO, (WIDTH-220, 36))
        # question
        qsurf = FONT_M.render(self.q["q"], True, WHITE)
        surf.blit(qsurf, (28, 96))
        for b in self.opts: b.draw(surf)
        self.back.draw(surf)

# ---------- PATTERN SCENE ----------
class PatternScene(SceneBase):
    def __init__(self, level):
        self.game = "Pattern"
        self.level = level
        self.sequence = PATTERN[level]
        self.state = "show"  # show -> play
        self.show_idx = 0
        self.last_show = time.time()
        self.start_time = time.time()
        self.player_idx = 0
        self.tiles = []
    def start_play(self):
        uniq = list(dict.fromkeys(self.sequence))
        pool = ["🔒","⚠️","🎣","🛡️","🔥","A","B","C"]
        distractors = [p for p in pool if p not in uniq]
        random.shuffle(distractors)
        tiles = uniq + distractors[:min(4,len(distractors))]
        random.shuffle(tiles)
        self.tiles = tiles
    def handle_event(self, ev):
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button==1 and self.state=="play":
            mx,my = ev.pos
            cols = 8
            size = 72; gap = 12
            sx = 80; sy = 200
            for i,t in enumerate(self.tiles):
                r,c = divmod(i, cols)
                x = sx + c*(size+gap); y = sy + r*(size+gap)
                if pygame.Rect(x,y,size,size).collidepoint(mx,my):
                    self.on_tile_click(t)
        if ev.type == pygame.KEYDOWN and ev.key==pygame.K_ESCAPE:
            switch_scene(LevelSelectScene("Pattern"))
    def on_tile_click(self, tile):
        expected = self.sequence[self.player_idx]
        if tile == expected:
            self.player_idx += 1
            if self.player_idx >= len(self.sequence):
                mark_cleared(self.game, self.level)
                switch_scene(Transient("Sequence matched! 🎉", LevelSelectScene("Pattern")))
        else:
            switch_scene(Transient("Wrong tile", LevelSelectScene("Pattern")))
    def update(self):
        if time.time() - self.start_time > LEVEL_TIME:
            switch_scene(Transient("Time's up!", LevelSelectScene("Pattern")))
            return
        if self.state=="show":
            if time.time() - self.last_show > 0.7:
                self.show_idx += 1
                self.last_show = time.time()
                if self.show_idx > len(self.sequence):
                    self.state = "play"
                    self.start_play()
    def draw(self, surf):
        surf.fill(BG)
        draw_text(surf, f"Pattern — Level {self.level+1}", FONT_L, ACCENT, (28,28))
        draw_text(surf, f"Time: {max(0, LEVEL_TIME - int(time.time()-self.start_time))}s", FONT_M, INFO, (WIDTH-240, 36))
        if self.state=="show":
            idx = min(len(self.sequence)-1, max(0,self.show_idx-1))
            txt = self.sequence[idx] if self.show_idx>0 else ""
            center_text(surf, txt, FONT_L, WHITE, HEIGHT//2 - 30)
            center_text(surf, "Watch the sequence...", FONT_S, GRAY, HEIGHT//2 + 40)
        else:
            center_text(surf, "Click tiles in the same order", FONT_S, WHITE, 160)
            cols = 8
            size = 72; gap = 12
            sx = 80; sy = 200
            for i,t in enumerate(self.tiles):
                r,c = divmod(i, cols)
                x = sx + c*(size+gap); y = sy + r*(size+gap)
                pygame.draw.rect(surf, PANEL, (x,y,size,size), border_radius=6)
                center_text(surf, t, FONT_M, WHITE, y + size//2 - FONT_M.get_linesize()//2)

# ---------- MEMORY SCENE ----------
class MemoryScene(SceneBase):
    def __init__(self, level):
        self.game = "Memory"
        self.level = level
        self.cards = MEMORY[level].copy()
        random.shuffle(self.cards)
        self.flipped = []   # indices currently flipped and visible
        self.matched = set()
        self.resolve_at = None  # timestamp when to resolve a pair
        self.start_time = time.time()
    def handle_event(self, ev):
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button==1:
            mx,my = ev.pos
            cols = min(8, int(len(self.cards)**0.5)+1)
            size = 64; gap = 10; sx = 80; sy = 160
            for i,val in enumerate(self.cards):
                r,c = divmod(i, cols)
                x = sx + c*(size+gap); y = sy + r*(size+gap)
                if pygame.Rect(x,y,size,size).collidepoint(mx,my):
                    if i in self.matched or i in self.flipped:
                        continue
                    self.flip(i)
        if ev.type == pygame.KEYDOWN and ev.key==pygame.K_ESCAPE:
            switch_scene(LevelSelectScene("Memory"))
    def flip(self, idx):
        if len(self.flipped) >= 2 or self.resolve_at is not None:
            return
        self.flipped.append(idx)
        if len(self.flipped) == 2:
            self.resolve_at = time.time() + 0.6
    def update(self):
        if time.time() - self.start_time > LEVEL_TIME:
            switch_scene(Transient("Time's up!", LevelSelectScene("Memory")))
            return
        if self.resolve_at and time.time() >= self.resolve_at:
            i1,i2 = self.flipped
            if self.cards[i1] == self.cards[i2]:
                self.matched.add(i1); self.matched.add(i2)
                if len(self.matched) == len(self.cards):
                    mark_cleared(self.game, self.level)
                    switch_scene(Transient("All matched! 🎉", LevelSelectScene("Memory")))
            # reset flip state
            self.flipped = []
            self.resolve_at = None
    def draw(self, surf):
        surf.fill(BG)
        draw_text(surf, f"Memory — Level {self.level+1}", FONT_L, ACCENT, (28,28))
        draw_text(surf, f"Time: {max(0, LEVEL_TIME - int(time.time()-self.start_time))}s", FONT_M, INFO, (WIDTH-240, 36))
        cols = min(8, int(len(self.cards)**0.5)+1)
        size = 64; gap = 10; sx = 80; sy = 160
        for i,val in enumerate(self.cards):
            r,c = divmod(i, cols)
            x = sx + c*(size+gap); y = sy + r*(size+gap)
            rect = pygame.Rect(x,y,size,size)
            if i in self.matched:
                pygame.draw.rect(surf, (80,160,80), rect, border_radius=6)
                center_text(surf, val, FONT_S, BLACK, y+12)
            elif i in self.flipped:
                pygame.draw.rect(surf, (220,220,220), rect, border_radius=6)
                center_text(surf, val, FONT_S, BLACK, y+12)
            else:
                pygame.draw.rect(surf, PANEL, rect, border_radius=6)
                center_text(surf, "?", FONT_S, WHITE, y+12)

# ---------- MATCHING SCENE ----------
class MatchingScene(SceneBase):
    def __init__(self, level):
        self.game = "Matching"
        self.level = level
        self.items = MATCHING[level].copy()
        random.shuffle(self.items)
        self.flipped = []
        self.matched = set()
        self.resolve_at = None
        self.start_time = time.time()
    def handle_event(self, ev):
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button==1:
            mx,my = ev.pos
            cols = 3
            w = 220; h = 64; sx = 80; sy = 160; gapx = 24; gapy = 16
            for i,val in enumerate(self.items):
                r,c = divmod(i, cols)
                x = sx + c*(w+gapx); y = sy + r*(h+gapy)
                if pygame.Rect(x,y,w,h).collidepoint(mx,my):
                    if i in self.matched or i in self.flipped: continue
                    self.select(i)
        if ev.type == pygame.KEYDOWN and ev.key==pygame.K_ESCAPE:
            switch_scene(LevelSelectScene("Matching"))
    def select(self, idx):
        if len(self.flipped)>=2 or self.resolve_at is not None: return
        self.flipped.append(idx)
        if len(self.flipped)==2:
            self.resolve_at = time.time() + 0.6
    def update(self):
        if time.time() - self.start_time > LEVEL_TIME:
            switch_scene(Transient("Time's up!", LevelSelectScene("Matching")))
            return
        if self.resolve_at and time.time() >= self.resolve_at:
            i1,i2 = self.flipped
            v1 = self.items[i1]; v2 = self.items[i2]
            # check original pairs in MATCHING[level] (flattened pairs)
            original = MATCHING[self.level]
            is_pair = False
            for j in range(0, len(original), 2):
                a = original[j]; b = original[j+1]
                if (v1==a and v2==b) or (v1==b and v2==a):
                    is_pair = True
                    break
            if is_pair:
                self.matched.add(i1); self.matched.add(i2)
                # all matched?
                if len(self.matched)//2 == len(original)//2:
                    mark_cleared(self.game, self.level)
                    switch_scene(Transient("All matched! 🎉", LevelSelectScene("Matching")))
            # reset
            self.flipped = []
            self.resolve_at = None
    def draw(self, surf):
        surf.fill(BG)
        draw_text(surf, f"Matching — Level {self.level+1}", FONT_L, ACCENT, (28,28))
        draw_text(surf, f"Time: {max(0, LEVEL_TIME - int(time.time()-self.start_time))}s", FONT_M, INFO, (WIDTH-260, 36))
        cols = 3
        w = 220; h = 64; sx = 80; sy = 160; gapx = 24; gapy = 16
        for i,val in enumerate(self.items):
            r,c = divmod(i, cols)
            x = sx + c*(w+gapx); y = sy + r*(h+gapy)
            rect = pygame.Rect(x,y,w,h)
            if i in self.matched:
                pygame.draw.rect(surf, (80,160,80), rect, border_radius=8)
                draw_text(surf, str(val), FONT_M, BLACK, (x+12,y+16))
            elif i in self.flipped:
                pygame.draw.rect(surf, (220,220,220), rect, border_radius=8)
                draw_text(surf, str(val), FONT_M, BLACK, (x+12,y+16))
            else:
                pygame.draw.rect(surf, PANEL, rect, border_radius=8)
                draw_text(surf, "?", FONT_M, WHITE, (x+12,y+16))

# ---------- LOGIC SCENE ----------
class LogicScene(SceneBase):
    def __init__(self, level):
        self.game = "Logic"
        self.level = level
        self.data = LOGIC[level]
        self.start_time = time.time()
        self.opts = []
        self.create_buttons()
    def create_buttons(self):
        self.opts.clear()
        x = 80; y = 200; w = WIDTH-160; h = 56; gap = 12
        for i, opt in enumerate(self.data["opts"]):
            self.opts.append(Button((x, y + i*(h+gap), w, h), opt, onclick=lambda idx=i: self.choose(idx)))
        self.back = Button((20,20,120,44), "Back", onclick=lambda: switch_scene(LevelSelectScene("Logic")))
    def choose(self, idx):
        if idx == self.data["a"]:
            mark_cleared(self.game, self.level)
            switch_scene(Transient("Correct! ✅", LevelSelectScene("Logic")))
        else:
            switch_scene(Transient("Incorrect", LevelSelectScene("Logic")))
    def handle_event(self, ev):
        for b in self.opts: b.handle_event(ev)
        self.back.handle_event(ev)
    def update(self):
        if time.time() - self.start_time > LEVEL_TIME:
            switch_scene(Transient("Time's up!", LevelSelectScene("Logic")))
    def draw(self, surf):
        surf.fill(BG)
        draw_text(surf, f"Logic — Level {self.level+1}", FONT_L, ACCENT, (28,28))
        draw_text(surf, f"Time: {max(0, LEVEL_TIME - int(time.time()-self.start_time))}s", FONT_M, INFO, (WIDTH-260, 36))
        qsurf = FONT_M.render(self.data["q"], True, WHITE)
        surf.blit(qsurf, (28, 120))
        for b in self.opts: b.draw(surf)

# ---------- Main loop ----------
def main():
    switch_scene(MenuScene())
    while True:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                save(SAVE)
                pygame.quit(); sys.exit()
            if SCENE:
                SCENE.handle_event(ev)
        if SCENE:
            SCENE.update()
            SCENE.draw(WIN)
        pygame.display.flip()
        CLOCK.tick(FPS)

if __name__ == "__main__":
    main()
