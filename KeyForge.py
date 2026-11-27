"""
KeyForge - Modern Karanlık Temalı Masaüstü Şifre Yöneticisi
Çoklu dil destekli (TR/EN), tamamen yerel (cihaz-içi) kasa.
Sadece Python standart kütüphaneleri kullanılarak geliştirilmiştir:
tkinter, json, secrets, string, os, math.
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import secrets
import string
import os
import math
import base64
import sys

try:
    from cryptography.fernet import Fernet, InvalidToken
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False

VAULT_FILE = "vault.json"
KDF_ITERATIONS = 390_000
CLIPBOARD_CLEAR_MS = 30_000  # panoyu 30 saniye sonra otomatik temizle
_VERIFIER_PLAINTEXT = b"KEYFORGE_VAULT_OK"


def _derive_key(password: str, salt: bytes) -> bytes:
    """Master password + salt -> Fernet uyumlu 32 byte anahtar (PBKDF2-HMAC-SHA256)."""
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=KDF_ITERATIONS)
    return base64.urlsafe_b64encode(kdf.derive(password.encode("utf-8")))

# ---------------------------------------------------------------------------
# Renk Paleti
# ---------------------------------------------------------------------------
BG_COLOR = "#121212"
CARD_COLOR = "#1e1e1e"
ACCENT_COLOR = "#4f8cff"
ACCENT_HOVER = "#3d75e0"
TEXT_COLOR = "#e0e0e0"
SUBTEXT_COLOR = "#9a9a9a"
ENTRY_BG = "#2a2a2a"
DANGER_COLOR = "#ff5c5c"
DANGER_HOVER = "#e04a4a"
SUCCESS_COLOR = "#3ddc84"
ULTRA_COLOR = "#bf5cff"
DICEWARE_COLOR = "#ffcf5c"

FONT_TITLE = ("Segoe UI", 18, "bold")
FONT_LABEL = ("Segoe UI", 10)
FONT_LABEL_BOLD = ("Segoe UI", 10, "bold")
FONT_ENTRY = ("Consolas", 11)
FONT_BUTTON = ("Segoe UI", 10, "bold")
FONT_MONO_SMALL = ("Consolas", 9)
FONT_LANG_BTN = ("Segoe UI", 9, "bold")

MIN_LEN = 8
MAX_LEN = 100
STANDARD_SYMBOLS = "!@#$%^&*"

MODES = ["kolay", "orta", "zor", "ultra", "diceware"]

MODE_CONFIG = {
    "kolay": {"length": 8, "required": [string.ascii_lowercase, string.digits],
              "alphabet": string.ascii_lowercase + string.digits},
    "orta": {"length": 12, "required": [string.ascii_uppercase, string.ascii_lowercase, string.digits],
             "alphabet": string.ascii_letters + string.digits},
    "zor": {"length": 16, "required": [string.ascii_uppercase, string.ascii_lowercase, string.digits, STANDARD_SYMBOLS],
            "alphabet": string.ascii_letters + string.digits + STANDARD_SYMBOLS},
    "ultra": {"length": 24, "required": [string.ascii_uppercase, string.ascii_lowercase, string.digits, string.punctuation],
              "alphabet": string.ascii_letters + string.digits + string.punctuation},
    "diceware": {"length": 28, "required": [], "alphabet": ""},
}

DICEWARE_WORDLIST = [
    "kartal", "orman", "deniz", "kurtaran", "yildiz", "gunes", "ates", "toprak",
    "ruzgar", "bulut", "yagmur", "kelebek", "aslan", "kaplan", "balina", "yunus",
    "dag", "vadi", "nehir", "golge", "isik", "kristal", "elmas", "altin",
    "gumus", "bakir", "demir", "celik", "ahsap", "tas", "kaya", "kum",
    "cicek", "yaprak", "kok", "dal", "mevsim", "kis", "yaz", "bahar",
    "sonbahar", "gece", "gunduz", "sabah", "aksam", "zaman", "an", "sonsuz",
    "ufuk", "pusula", "harita", "yolculuk", "macera", "kesif", "gezgin", "kaptan",
    "gemi", "capa", "liman", "ada", "koy", "plaj", "dalga", "firtina",
    "simsek", "gokkusagi", "bulutsu", "galaksi", "gezegen", "uydu", "roket", "ufo",
    "robot", "devre", "sensor", "motor", "piston", "vida", "civata", "kilit",
    "anahtar", "kapi", "pencere", "kule", "kopru", "kale", "sur", "bahce",
    "meydan", "sokak", "cadde", "patika", "cadi", "buyu", "ejderha",
    "anka", "phoenix", "gri", "mavi", "yesil", "kirmizi", "mor", "turuncu",
    "siyah", "beyaz", "bronz", "safir", "yakut", "zumrut",
    # --- Not: Gerçek diceware güvenliği için EFF'in 7776 kelimelik listesi gibi
    # çok daha büyük bir sözlük kullanılmalıdır. Aşağıdaki ek kelimeler havuzu
    # büyütmek için eklenmiştir; üretimde büyük bir sözlük kullanın. ---
    "orman2", "pamuk", "kayin", "cam", "fincan", "tabak", "catal", "kasik",
    "bicak", "tencere", "firin", "soba", "mum", "fener", "lamba", "ayna",
    "halı", "perde", "yastik", "yorgan", "yatak", "koltuk", "masa", "sandalye",
    "defter", "kalem", "silgi", "cetvel", "kitap", "gazete", "dergi", "harf",
    "kelime", "cumle", "sayfa", "kapak", "sirt", "omuz", "kol", "bacak",
    "parmak", "avuç", "yumruk", "kalp", "beyin", "goz", "kulak", "burun",
    "dudak", "dil", "dis", "cene", "sac", "kas", "kirpik", "alin",
    "yanak", "boyun", "bilek", "topuk", "tirnak", "deri", "kemik", "kas2",
    "nefes", "uyku", "ruya", "hayal", "duygu", "dusunce", "fikir", "bilgi",
    "akil", "mantik", "sezgi", "vicdan", "sabir", "cesaret", "umut", "sevgi",
    "dostluk", "aile", "arkadas", "komsu", "misafir", "ogretmen", "ogrenci",
    "doktor", "hemsire", "mimar", "muhendis", "asci", "cilingir", "marangoz",
    "terzi", "ressam", "heykel", "muzik", "sarki", "dans", "tiyatro", "sinema",
    "roman", "siir", "oyku", "masal", "efsane", "destan", "tarih", "cografya",
    "matematik", "fizik", "kimya", "biyoloji", "astronomi", "jeoloji",
    "ekonomi", "siyaset", "hukuk", "felsefe", "psikoloji", "sosyoloji",
]

# ---------------------------------------------------------------------------
# Çoklu Dil Metinleri
# ---------------------------------------------------------------------------
TEXTS = {
    "tr": {
        "app_title": "Şifre Yöneticisi",
        "header": "🔐 KeyForge",
        "gen_card_title": "Şifre Oluştur",
        "mode_labels": {"kolay": "Kolay", "orta": "Orta", "zor": "Zor", "ultra": "Ultra", "diceware": "Diceware"},
        "mode_desc": {
            "kolay": "Sadece küçük harf ve rakamlar kullanılır. Hızlı ve basit şifreler için uygundur.",
            "orta": "Büyük/küçük harf ve rakamlar içerir. Günlük kullanım için dengeli güvenlik sunar.",
            "zor": f"Büyük/küçük harf, rakamlar ve standart özel semboller ({STANDARD_SYMBOLS}) içerir.",
            "ultra": "Büyük/küçük harf, rakamlar ve tüm genişletilmiş özel sembol/noktalama işaretlerini "
                     "kapsayan, maksimum entropili mod.",
            "diceware": "Rastgele seçilmiş, akılda kalıcı kelimelerin '-' ile birleştirilmesiyle "
                        "oluşturulan, hatırlaması kolay ama güçlü şifreler üretir.",
        },
        "length_label": "Uzunluk:",
        "wordcount_label": "Kelime Sayısı:",
        "length_range": "({0}-{1})",
        "generate_btn": "Üret",
        "strength_label": "Güç:",
        "strength_levels": {"none": "-", "weak": "Zayıf", "medium": "Orta", "strong": "Güçlü", "very_strong": "Çok Güçlü"},
        "entropy_label_empty": "Entropi: -",
        "entropy_label": "Entropi: {bits:.1f} bit — Kırılması tahmini: {time}",
        "save_card_title": "Kasaya Kaydet",
        "platform_label": "Platform (örn: GitHub)",
        "username_label": "Kullanıcı Adı / E-posta",
        "save_btn": "💾 Kasaya Kaydet",
        "list_card_title": "Kayıtlı Hesaplar",
        "col_platform": "Platform",
        "col_username": "Kullanıcı Adı",
        "col_password": "Şifre",
        "copy_btn": "📋 Şifreyi Kopyala",
        "delete_btn": "🗑 Seçileni Sil",
        "local_note": "📍 Tamamen yerel: vault.json cihazınızda saklanır, hiçbir sunucuya gönderilmez.",
        "msg_missing_title": "Eksik Bilgi",
        "msg_missing_body": "Lütfen platform, kullanıcı adı ve şifre alanlarını doldurun.",
        "msg_saved_title": "Başarılı",
        "msg_saved_body": "{platform} hesabı kasaya kaydedildi.",
        "msg_no_selection_title": "Seçim Yok",
        "msg_no_selection_body": "Lütfen listeden bir hesap seçin.",
        "msg_copied_title": "Kopyalandı",
        "msg_copied_body": "Şifre panoya kopyalandı.",
        "msg_confirm_title": "Onay",
        "msg_confirm_body": "'{platform}' hesabını silmek istediğinize emin misiniz?",
        "msg_backup_title": "Kasa Formatı Güncellendi",
        "msg_backup_body": "Eski/uyumsuz bir '{file}' dosyası bulundu.\n"
                            "Bu dosya '{backup}' olarak yedeklendi ve yeni, boş bir kasa ile başlanıyor.",
        "master_set_title": "Ana Parola Oluştur",
        "master_set_prompt": "Kasanızı korumak için bir ana parola belirleyin (en az 8 karakter).\n"
                              "Bu parolayı unutursanız kasanızdaki veriler kurtarılamaz!",
        "master_confirm_prompt": "Ana parolayı tekrar girin:",
        "master_mismatch": "Girilen parolalar eşleşmiyor. Lütfen tekrar deneyin.",
        "master_too_short": "Ana parola en az 8 karakter olmalıdır.",
        "master_enter_title": "Ana Parola",
        "master_enter_prompt": "Kasayı açmak için ana parolanızı girin:",
        "master_wrong": "Ana parola yanlış.",
        "master_cancelled": "Ana parola girilmeden uygulama başlatılamaz.",
        "crypto_missing": "Bu uygulamanın çalışması için 'cryptography' paketi gereklidir.\n"
                           "Kurmak için: pip install cryptography",
        "msg_clipboard_cleared": "Şifre panodan otomatik olarak temizlendi.",
        "crack_time": {
            "lt_1s": "1 saniyeden az", "seconds": "{0:.0f} saniye", "minutes": "{0:.1f} dakika",
            "hours": "{0:.1f} saat", "days": "{0:.1f} gün", "years": "{0:,.0f} yıl",
            "million_years": "{0:,.1f} milyon yıl", "billion_years": "{0:,.1f} milyar yıl",
            "trillion_years": "{0:,.1f} trilyon yıl",
        },
    },
    "en": {
        "app_title": "Password Manager",
        "header": "🔐 KeyForge",
        "gen_card_title": "Generate Password",
        "mode_labels": {"kolay": "Easy", "orta": "Medium", "zor": "Hard", "ultra": "Ultra", "diceware": "Diceware"},
        "mode_desc": {
            "kolay": "Uses only lowercase letters and digits. Suitable for quick, simple passwords.",
            "orta": "Includes upper/lowercase letters and digits. Balanced security for daily use.",
            "zor": f"Includes upper/lowercase letters, digits and standard special symbols ({STANDARD_SYMBOLS}).",
            "ultra": "Includes upper/lowercase letters, digits and the full extended set of special "
                     "symbols/punctuation. Maximum-entropy mode.",
            "diceware": "Generates memorable yet strong passwords by combining randomly chosen "
                        "words with '-'.",
        },
        "length_label": "Length:",
        "wordcount_label": "Word Count:",
        "length_range": "({0}-{1})",
        "generate_btn": "Generate",
        "strength_label": "Strength:",
        "strength_levels": {"none": "-", "weak": "Weak", "medium": "Medium", "strong": "Strong", "very_strong": "Very Strong"},
        "entropy_label_empty": "Entropy: -",
        "entropy_label": "Entropy: {bits:.1f} bits — Estimated crack time: {time}",
        "save_card_title": "Save to Vault",
        "platform_label": "Platform (e.g. GitHub)",
        "username_label": "Username / Email",
        "save_btn": "💾 Save to Vault",
        "list_card_title": "Saved Accounts",
        "col_platform": "Platform",
        "col_username": "Username",
        "col_password": "Password",
        "copy_btn": "📋 Copy Password",
        "delete_btn": "🗑 Delete Selected",
        "local_note": "📍 Fully local: vault.json is stored on your device only, never sent to a server.",
        "msg_missing_title": "Missing Information",
        "msg_missing_body": "Please fill in the platform, username and password fields.",
        "msg_saved_title": "Success",
        "msg_saved_body": "{platform} account saved to vault.",
        "msg_no_selection_title": "No Selection",
        "msg_no_selection_body": "Please select an account from the list.",
        "msg_copied_title": "Copied",
        "msg_copied_body": "Password copied to clipboard.",
        "msg_confirm_title": "Confirm",
        "msg_confirm_body": "Are you sure you want to delete '{platform}'?",
        "msg_backup_title": "Vault Format Updated",
        "msg_backup_body": "An old/incompatible '{file}' file was found.\n"
                            "It has been backed up as '{backup}' and a new, empty vault has been started.",
        "master_set_title": "Create Master Password",
        "master_set_prompt": "Set a master password to protect your vault (at least 8 characters).\n"
                              "If you forget this password, your vault data cannot be recovered!",
        "master_confirm_prompt": "Re-enter the master password:",
        "master_mismatch": "The passwords you entered do not match. Please try again.",
        "master_too_short": "The master password must be at least 8 characters long.",
        "master_enter_title": "Master Password",
        "master_enter_prompt": "Enter your master password to unlock the vault:",
        "master_wrong": "Incorrect master password.",
        "master_cancelled": "The application cannot start without a master password.",
        "crypto_missing": "This application requires the 'cryptography' package to run.\n"
                           "Install it with: pip install cryptography",
        "msg_clipboard_cleared": "Password was automatically cleared from the clipboard.",
        "crack_time": {
            "lt_1s": "less than 1 second", "seconds": "{0:.0f} seconds", "minutes": "{0:.1f} minutes",
            "hours": "{0:.1f} hours", "days": "{0:.1f} days", "years": "{0:,.0f} years",
            "million_years": "{0:,.1f} million years", "billion_years": "{0:,.1f} billion years",
            "trillion_years": "{0:,.1f} trillion years",
        },
    },
}


class FlatButton(tk.Button):
    """Düz tasarımlı, hover efektli özel buton bileşeni."""

    def __init__(self, master, bg=ACCENT_COLOR, hover_bg=ACCENT_HOVER, fg="white", **kwargs):
        super().__init__(
            master, bg=bg, fg=fg, activebackground=hover_bg, activeforeground=fg,
            font=FONT_BUTTON, relief="flat", bd=0, cursor="hand2", padx=10, pady=6,
            **kwargs,
        )
        self._bg = bg
        self._hover_bg = hover_bg
        self.bind("<Enter>", lambda e: self.config(bg=self._hover_bg))
        self.bind("<Leave>", lambda e: self.config(bg=self._bg))


class PasswordManagerApp:
    def __init__(self, root):
        self.root = root
        self.lang = "tr"

        if not CRYPTO_AVAILABLE:
            messagebox.showerror("KeyForge", self.t("crypto_missing"))
            self.root.destroy()
            sys.exit(1)

        self.root.withdraw()  # ana parola girilene kadar pencereyi gizle

        self.root.geometry("600x860")
        self.root.minsize(600, 800)
        self.root.configure(bg=BG_COLOR)

        self.mode_var = tk.StringVar(value="orta")
        self.length_var = tk.IntVar(value=MODE_CONFIG["orta"]["length"])
        self.password_var = tk.StringVar()
        self.platform_var = tk.StringVar()
        self.username_var = tk.StringVar()

        self._fernet = None
        self._clipboard_token = None
        self._last_generated = {}

        if not self._unlock_vault():
            messagebox.showwarning("KeyForge", self.t("master_cancelled"))
            self.root.destroy()
            sys.exit(0)

        self.root.deiconify()
        self._build_ui()
        self._apply_language()
        self._refresh_table()

    # ------------------------------------------------------------------
    def t(self, key):
        return TEXTS[self.lang][key]

    def _set_language(self, lang):
        if lang == self.lang:
            return
        self.lang = lang
        self._apply_language()
        self._update_strength()

    # ------------------------------------------------------------------
    # Arayüz Kurulumu
    # ------------------------------------------------------------------
    def _build_ui(self):
        title_frame = tk.Frame(self.root, bg=BG_COLOR)
        title_frame.pack(fill="x", padx=20, pady=(18, 10))

        self.header_label = tk.Label(title_frame, font=FONT_TITLE, bg=BG_COLOR, fg=TEXT_COLOR)
        self.header_label.pack(side="left")

        lang_frame = tk.Frame(title_frame, bg=BG_COLOR)
        lang_frame.pack(side="right")

        self.btn_tr = tk.Button(
            lang_frame, text="🇹🇷 TR", font=FONT_LANG_BTN, bg=CARD_COLOR, fg=TEXT_COLOR,
            activebackground=ACCENT_COLOR, activeforeground="white", relief="flat", bd=0,
            cursor="hand2", padx=8, pady=4, command=lambda: self._set_language("tr"),
        )
        self.btn_tr.pack(side="left", padx=(0, 4))

        self.btn_en = tk.Button(
            lang_frame, text="🇬🇧 EN", font=FONT_LANG_BTN, bg=CARD_COLOR, fg=TEXT_COLOR,
            activebackground=ACCENT_COLOR, activeforeground="white", relief="flat", bd=0,
            cursor="hand2", padx=8, pady=4, command=lambda: self._set_language("en"),
        )
        self.btn_en.pack(side="left")

        # ---------------- Şifre Oluşturucu Kartı ----------------
        gen_card = tk.Frame(self.root, bg=CARD_COLOR)
        gen_card.pack(fill="x", padx=20, pady=8)

        self.gen_card_title = tk.Label(gen_card, font=FONT_LABEL_BOLD, bg=CARD_COLOR, fg=TEXT_COLOR)
        self.gen_card_title.pack(anchor="w", padx=14, pady=(12, 8))

        mode_row = tk.Frame(gen_card, bg=CARD_COLOR)
        mode_row.pack(fill="x", padx=14, pady=(0, 6))

        self.mode_radiobuttons = {}
        for value in MODES:
            color = ULTRA_COLOR if value == "ultra" else (DICEWARE_COLOR if value == "diceware" else TEXT_COLOR)
            rb = tk.Radiobutton(
                mode_row, value=value, variable=self.mode_var, command=self._on_mode_change,
                bg=CARD_COLOR, fg=color, selectcolor=ENTRY_BG, activebackground=CARD_COLOR,
                activeforeground=color, font=FONT_LABEL_BOLD if value in ("ultra", "diceware") else FONT_LABEL,
                highlightthickness=0,
            )
            rb.pack(side="left", padx=(0, 10))
            self.mode_radiobuttons[value] = rb

        self.mode_desc_label = tk.Label(
            gen_card, text="", font=("Segoe UI", 9), bg=CARD_COLOR, fg=SUBTEXT_COLOR,
            wraplength=540, justify="left"
        )
        self.mode_desc_label.pack(anchor="w", padx=14, pady=(0, 10))

        length_row = tk.Frame(gen_card, bg=CARD_COLOR)
        length_row.pack(fill="x", padx=14, pady=(0, 10))

        self.length_label_text = tk.Label(length_row, font=FONT_LABEL, bg=CARD_COLOR, fg=SUBTEXT_COLOR)
        self.length_label_text.pack(side="left")

        self.length_spin = tk.Spinbox(
            length_row, from_=MIN_LEN, to=MAX_LEN, textvariable=self.length_var,
            font=FONT_ENTRY, bg=ENTRY_BG, fg=TEXT_COLOR, insertbackground=TEXT_COLOR,
            relief="flat", width=6, justify="center", buttonbackground=ENTRY_BG,
        )
        self.length_spin.pack(side="left", padx=(10, 0), ipady=4)

        self.length_range_label = tk.Label(length_row, font=FONT_LABEL, bg=CARD_COLOR, fg=SUBTEXT_COLOR)
        self.length_range_label.pack(side="left", padx=(8, 0))

        pass_row = tk.Frame(gen_card, bg=CARD_COLOR)
        pass_row.pack(fill="x", padx=14, pady=(4, 4))

        self.password_entry = tk.Entry(
            pass_row, textvariable=self.password_var, font=FONT_ENTRY, bg=ENTRY_BG,
            fg=TEXT_COLOR, insertbackground=TEXT_COLOR, relief="flat",
        )
        self.password_entry.pack(side="left", fill="x", expand=True, ipady=6, padx=(0, 8))
        self.password_entry.bind("<KeyRelease>", self._update_strength)

        self.generate_btn = FlatButton(pass_row, command=self._generate_password)
        self.generate_btn.pack(side="left")

        strength_row = tk.Frame(gen_card, bg=CARD_COLOR)
        strength_row.pack(fill="x", padx=14, pady=(4, 4))

        self.strength_caption = tk.Label(strength_row, font=FONT_LABEL, bg=CARD_COLOR, fg=SUBTEXT_COLOR)
        self.strength_caption.pack(side="left")
        self.strength_label = tk.Label(strength_row, text="-", font=FONT_LABEL_BOLD, bg=CARD_COLOR, fg=SUBTEXT_COLOR)
        self.strength_label.pack(side="left", padx=(6, 0))

        self.strength_bar = tk.Frame(strength_row, bg=ENTRY_BG, height=6)
        self.strength_bar.pack(side="left", fill="x", expand=True, padx=(14, 0))
        self.strength_fill = tk.Frame(self.strength_bar, bg=ENTRY_BG, height=6)
        self.strength_fill.place(x=0, y=0, relheight=1, width=0)

        entropy_row = tk.Frame(gen_card, bg=CARD_COLOR)
        entropy_row.pack(fill="x", padx=14, pady=(2, 14))

        self.entropy_label = tk.Label(
            entropy_row, text="", font=FONT_MONO_SMALL, bg=CARD_COLOR, fg=SUBTEXT_COLOR,
            wraplength=540, justify="left"
        )
        self.entropy_label.pack(anchor="w")

        # ---------------- Kasaya Kaydet Kartı ----------------
        save_card = tk.Frame(self.root, bg=CARD_COLOR)
        save_card.pack(fill="x", padx=20, pady=8)

        self.save_card_title = tk.Label(save_card, font=FONT_LABEL_BOLD, bg=CARD_COLOR, fg=TEXT_COLOR)
        self.save_card_title.pack(anchor="w", padx=14, pady=(12, 6))

        self.platform_label = tk.Label(save_card, font=FONT_LABEL, bg=CARD_COLOR, fg=SUBTEXT_COLOR)
        self.platform_label.pack(anchor="w", padx=14)
        self.platform_entry = tk.Entry(
            save_card, textvariable=self.platform_var, font=FONT_ENTRY, bg=ENTRY_BG, fg=TEXT_COLOR,
            insertbackground=TEXT_COLOR, relief="flat",
        )
        self.platform_entry.pack(fill="x", padx=14, pady=(2, 8), ipady=6)

        self.username_label = tk.Label(save_card, font=FONT_LABEL, bg=CARD_COLOR, fg=SUBTEXT_COLOR)
        self.username_label.pack(anchor="w", padx=14)
        self.username_entry = tk.Entry(
            save_card, textvariable=self.username_var, font=FONT_ENTRY, bg=ENTRY_BG, fg=TEXT_COLOR,
            insertbackground=TEXT_COLOR, relief="flat",
        )
        self.username_entry.pack(fill="x", padx=14, pady=(2, 8), ipady=6)

        self.save_btn = FlatButton(save_card, command=self._save_to_vault)
        self.save_btn.pack(fill="x", padx=14, pady=(6, 4))

        self.local_note_label = tk.Label(
            save_card, font=("Segoe UI", 8), bg=CARD_COLOR, fg=SUBTEXT_COLOR, wraplength=540, justify="left"
        )
        self.local_note_label.pack(anchor="w", padx=14, pady=(0, 12))

        # ---------------- Kasa Listesi ----------------
        list_card = tk.Frame(self.root, bg=CARD_COLOR)
        list_card.pack(fill="both", expand=True, padx=20, pady=(8, 20))

        self.list_card_title = tk.Label(list_card, font=FONT_LABEL_BOLD, bg=CARD_COLOR, fg=TEXT_COLOR)
        self.list_card_title.pack(anchor="w", padx=14, pady=(12, 6))

        # Butonlar alta sabitlenir (side="bottom"); pencere boyutu ne olursa
        # olsun kesilmeden, simetrik iki eşit sütun halinde kalır.
        btn_row = tk.Frame(list_card, bg=CARD_COLOR)
        btn_row.pack(side="bottom", fill="x", padx=14, pady=(8, 14))
        btn_row.columnconfigure(0, weight=1, uniform="btns")
        btn_row.columnconfigure(1, weight=1, uniform="btns")

        self.copy_btn = FlatButton(btn_row, command=self._copy_selected)
        self.copy_btn.grid(row=0, column=0, sticky="ew", padx=(0, 6))

        self.delete_btn = FlatButton(btn_row, bg=DANGER_COLOR, hover_bg=DANGER_HOVER, command=self._delete_selected)
        self.delete_btn.grid(row=0, column=1, sticky="ew", padx=(6, 0))

        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "Treeview", background=ENTRY_BG, foreground=TEXT_COLOR, fieldbackground=ENTRY_BG,
            rowheight=26, borderwidth=0, font=FONT_LABEL,
        )
        style.configure(
            "Treeview.Heading", background=CARD_COLOR, foreground=SUBTEXT_COLOR,
            font=FONT_LABEL_BOLD, relief="flat",
        )
        style.map("Treeview", background=[("selected", ACCENT_COLOR)])

        columns = ("platform", "username", "password")
        self.tree = ttk.Treeview(list_card, columns=columns, show="headings", style="Treeview")
        self.tree.column("platform", width=140)
        self.tree.column("username", width=180)
        self.tree.column("password", width=150)
        self.tree.pack(fill="both", expand=True, padx=14, pady=(0, 4))

    # ------------------------------------------------------------------
    # Dil Uygulama (tüm metinleri günceller)
    # ------------------------------------------------------------------
    def _apply_language(self):
        self.root.title(self.t("app_title"))
        self.header_label.config(text=self.t("header"))

        self.btn_tr.config(relief="sunken" if self.lang == "tr" else "flat",
                            bg=ACCENT_COLOR if self.lang == "tr" else CARD_COLOR,
                            fg="white" if self.lang == "tr" else TEXT_COLOR)
        self.btn_en.config(relief="sunken" if self.lang == "en" else "flat",
                            bg=ACCENT_COLOR if self.lang == "en" else CARD_COLOR,
                            fg="white" if self.lang == "en" else TEXT_COLOR)

        self.gen_card_title.config(text=self.t("gen_card_title"))
        for value, rb in self.mode_radiobuttons.items():
            rb.config(text=self.t("mode_labels")[value])

        is_diceware = self.mode_var.get() == "diceware"
        self.length_label_text.config(text=self.t("wordcount_label") if is_diceware else self.t("length_label"))
        lo, hi = (3, 12) if is_diceware else (MIN_LEN, MAX_LEN)
        self.length_range_label.config(text=self.t("length_range").format(lo, hi))

        self.generate_btn.config(text=self.t("generate_btn"))
        self.strength_caption.config(text=self.t("strength_label"))

        self.save_card_title.config(text=self.t("save_card_title"))
        self.platform_label.config(text=self.t("platform_label"))
        self.username_label.config(text=self.t("username_label"))
        self.save_btn.config(text=self.t("save_btn"))
        self.local_note_label.config(text=self.t("local_note"))

        self.list_card_title.config(text=self.t("list_card_title"))
        self.tree.heading("platform", text=self.t("col_platform"))
        self.tree.heading("username", text=self.t("col_username"))
        self.tree.heading("password", text=self.t("col_password"))

        self.copy_btn.config(text=self.t("copy_btn"))
        self.delete_btn.config(text=self.t("delete_btn"))

        self._on_mode_change()

    # ------------------------------------------------------------------
    # Mod Değişimi
    # ------------------------------------------------------------------
    def _on_mode_change(self):
        mode = self.mode_var.get()
        config = MODE_CONFIG[mode]
        is_diceware = mode == "diceware"

        self.length_spin.config(state="disabled" if is_diceware else "normal")
        self.length_label_text.config(text=self.t("wordcount_label") if is_diceware else self.t("length_label"))

        if is_diceware:
            self.length_var.set(6)
            self.length_spin.config(from_=3, to=12)
            self.length_range_label.config(text=self.t("length_range").format(3, 12))
        else:
            self.length_spin.config(from_=MIN_LEN, to=MAX_LEN)
            self.length_var.set(config["length"])
            self.length_range_label.config(text=self.t("length_range").format(MIN_LEN, MAX_LEN))

        self.mode_desc_label.config(text=self.t("mode_desc")[mode])

    # ------------------------------------------------------------------
    # Şifre Üretimi
    # ------------------------------------------------------------------
    def _generate_password(self):
        mode = self.mode_var.get()

        if mode == "diceware":
            try:
                word_count = max(3, min(12, int(self.length_var.get())))
            except (tk.TclError, ValueError):
                word_count = 6
            words = [secrets.choice(DICEWARE_WORDLIST) for _ in range(word_count)]
            words.append(str(secrets.randbelow(100)))
            password = "-".join(words)
            self._last_generated = {"password": password, "mode": "diceware", "word_count": word_count}
        else:
            try:
                length = int(self.length_var.get())
            except (tk.TclError, ValueError):
                length = MODE_CONFIG[mode]["length"]
            length = max(MIN_LEN, min(MAX_LEN, length))
            self.length_var.set(length)
            config = MODE_CONFIG[mode]
            password = self._generate_guaranteed(length, config["required"], config["alphabet"])
            self._last_generated = {
                "password": password, "mode": mode, "length": length,
                "pool_size": len(set(config["alphabet"])),
            }

        self.password_var.set(password)
        self._update_strength()

    @staticmethod
    def _generate_guaranteed(length, required_sets, alphabet):
        length = max(length, len(required_sets))
        password_chars = [secrets.choice(s) for s in required_sets]
        remaining = length - len(password_chars)
        password_chars += [secrets.choice(alphabet) for _ in range(remaining)]
        for i in range(len(password_chars) - 1, 0, -1):
            j = secrets.randbelow(i + 1)
            password_chars[i], password_chars[j] = password_chars[j], password_chars[i]
        return "".join(password_chars)

    # ------------------------------------------------------------------
    # Gerçek Zamanlı Shannon Entropisi ve Güç Ölçer
    # ------------------------------------------------------------------
    def _update_strength(self, event=None):
        pwd = self.password_var.get()
        score = self._calculate_strength(pwd)
        levels = self.t("strength_levels")

        if not pwd:
            text, color, ratio = levels["none"], SUBTEXT_COLOR, 0
        elif score <= 2:
            text, color, ratio = levels["weak"], DANGER_COLOR, 0.25
        elif score == 3:
            text, color, ratio = levels["medium"], "#ffa500", 0.5
        elif score == 4:
            text, color, ratio = levels["strong"], SUCCESS_COLOR, 0.75
        else:
            text, color, ratio = levels["very_strong"], SUCCESS_COLOR, 1.0

        self.strength_label.config(text=text, fg=color)
        self.strength_fill.config(bg=color)
        total_width = self.strength_bar.winfo_width() or 300
        self.strength_fill.place(x=0, y=0, relheight=1, width=int(total_width * ratio))

        self._update_entropy(pwd)

    def _update_entropy(self, pwd):
        if not pwd:
            self.entropy_label.config(text=self.t("entropy_label_empty"), fg=SUBTEXT_COLOR)
            return

        bits = self._estimate_keyspace_entropy_bits(pwd)
        crack_time = self._estimate_crack_time(bits)

        if bits < 40:
            color = DANGER_COLOR
        elif bits < 70:
            color = "#ffa500"
        elif bits < 100:
            color = SUCCESS_COLOR
        else:
            color = ULTRA_COLOR

        self.entropy_label.config(text=self.t("entropy_label").format(bits=bits, time=crack_time), fg=color)

    def _estimate_keyspace_entropy_bits(self, pwd: str) -> float:
        """Şifrenin ait olduğu arama uzayının (keyspace) büyüklüğüne dayalı,
        pratikte kullanılan entropi tahmini. Üretilen string'in kendi karakter
        frekans dağılımına bakan Shannon entropisi yanıltıcıdır (çünkü bir
        saldırgan hangi karakterin kaç kez geçtiğini bilmez, sadece olası havuzu
        bilir); bu yüzden havuz büyüklüğüne göre hesaplama yapılır.
        """
        last = self._last_generated
        if last.get("password") == pwd:
            if last.get("mode") == "diceware":
                word_count = last["word_count"]
                # word_count adet kelime (listeden) + sona eklenen 0-99 arası sayı
                return word_count * math.log2(len(DICEWARE_WORDLIST)) + math.log2(100)
            pool_size = max(last.get("pool_size", 1), 1)
            return last["length"] * math.log2(pool_size)

        # Elle girilmiş/değiştirilmiş bir şifre: içerdiği karakter sınıflarının
        # birleşim havuzuna göre tahmini entropi hesapla.
        pool_size = 0
        if any(c.islower() for c in pwd):
            pool_size += 26
        if any(c.isupper() for c in pwd):
            pool_size += 26
        if any(c.isdigit() for c in pwd):
            pool_size += 10
        if any(c in string.punctuation for c in pwd):
            pool_size += len(string.punctuation)
        if any(c not in string.printable for c in pwd) or pool_size == 0:
            pool_size = max(pool_size, 26)  # bilinmeyen/diğer karakterler için güvenli minimum

        return len(pwd) * math.log2(pool_size)

    def _estimate_crack_time(self, bits: float) -> str:
        ct = self.t("crack_time")
        guesses_per_second = 1e12
        total_combinations = 2 ** bits
        seconds = total_combinations / guesses_per_second / 2

        if seconds < 1:
            return ct["lt_1s"]
        minute, hour, day, year = 60, 3600, 86400, 31_536_000
        if seconds < minute:
            return ct["seconds"].format(seconds)
        if seconds < hour:
            return ct["minutes"].format(seconds / minute)
        if seconds < day:
            return ct["hours"].format(seconds / hour)
        if seconds < year:
            return ct["days"].format(seconds / day)
        years = seconds / year
        if years < 1e6:
            return ct["years"].format(years)
        if years < 1e12:
            return ct["million_years"].format(years / 1e6)
        if years < 1e15:
            return ct["billion_years"].format(years / 1e9)
        return ct["trillion_years"].format(years / 1e12)

    @staticmethod
    def _calculate_strength(pwd):
        if not pwd:
            return 0
        score = 0
        if len(pwd) >= 8:
            score += 1
        if len(pwd) >= 16:
            score += 1
        if any(c.islower() for c in pwd) and any(c.isupper() for c in pwd):
            score += 1
        if any(c.isdigit() for c in pwd):
            score += 1
        if any(c in string.punctuation for c in pwd):
            score += 1
        return score

    # ------------------------------------------------------------------
    # Yerel Kasa (Vault) İşlemleri — tamamen cihazda, şifrelenmiş vault.json
    # ------------------------------------------------------------------
    def _unlock_vault(self):
        """Mevcut kasayı ana parola ile açar ya da yoksa yeni bir kasa/ana parola oluşturur.
        Başarılı olursa self._fernet ve self.vault_data set edilir ve True döner."""
        if not os.path.exists(VAULT_FILE):
            return self._create_new_vault()

        try:
            with open(VAULT_FILE, "r", encoding="utf-8") as f:
                raw = json.load(f)
        except (json.JSONDecodeError, OSError):
            raw = None

        if not (isinstance(raw, dict) and {"salt", "check", "vault"} <= raw.keys()):
            # Eski (şifresiz) veya bozuk format -> yedekle ve yeni şifreli kasa oluştur
            self._backup_incompatible_vault()
            return self._create_new_vault()

        salt = base64.urlsafe_b64decode(raw["salt"])

        while True:
            pwd = simpledialog.askstring(
                self.t("master_enter_title"), self.t("master_enter_prompt"), show="*", parent=self.root
            )
            if pwd is None:
                return False
            key = _derive_key(pwd, salt)
            fernet = Fernet(key)
            try:
                if fernet.decrypt(raw["check"].encode("utf-8")) != _VERIFIER_PLAINTEXT:
                    raise InvalidToken
                vault_bytes = fernet.decrypt(raw["vault"].encode("utf-8"))
                self.vault_data = json.loads(vault_bytes.decode("utf-8"))
                self._fernet = fernet
                return True
            except (InvalidToken, ValueError, json.JSONDecodeError):
                messagebox.showerror(self.t("master_enter_title"), self.t("master_wrong"))

    def _create_new_vault(self):
        messagebox.showinfo(self.t("master_set_title"), self.t("master_set_prompt"))
        while True:
            pwd1 = simpledialog.askstring(
                self.t("master_set_title"), self.t("master_set_prompt"), show="*", parent=self.root
            )
            if pwd1 is None:
                return False
            if len(pwd1) < 8:
                messagebox.showerror(self.t("master_set_title"), self.t("master_too_short"))
                continue
            pwd2 = simpledialog.askstring(
                self.t("master_set_title"), self.t("master_confirm_prompt"), show="*", parent=self.root
            )
            if pwd2 is None:
                return False
            if pwd1 != pwd2:
                messagebox.showerror(self.t("master_set_title"), self.t("master_mismatch"))
                continue

            salt = secrets.token_bytes(16)
            key = _derive_key(pwd1, salt)
            self._fernet = Fernet(key)
            self.vault_data = []
            self.save_vault(salt_override=salt)
            return True

    def _backup_incompatible_vault(self):
        backup_name = VAULT_FILE + ".eski_format.bak"
        try:
            if os.path.exists(backup_name):
                os.remove(backup_name)
            os.rename(VAULT_FILE, backup_name)
            try:
                os.chmod(backup_name, 0o600)
            except OSError:
                pass
            messagebox.showinfo(
                self.t("msg_backup_title"),
                self.t("msg_backup_body").format(file=VAULT_FILE, backup=backup_name),
            )
        except OSError:
            pass

    def save_vault(self, salt_override=None):
        """Kasayı diske her zaman şifrelenmiş olarak yazar. salt_override yalnızca
        ilk kasa oluşturulurken (henüz dosyada saklı bir salt yokken) kullanılır."""
        if salt_override is not None:
            salt = salt_override
        else:
            with open(VAULT_FILE, "r", encoding="utf-8") as f:
                salt = base64.urlsafe_b64decode(json.load(f)["salt"])

        check_token = self._fernet.encrypt(_VERIFIER_PLAINTEXT).decode("utf-8")
        vault_token = self._fernet.encrypt(
            json.dumps(self.vault_data, ensure_ascii=False).encode("utf-8")
        ).decode("utf-8")

        payload = {
            "salt": base64.urlsafe_b64encode(salt).decode("utf-8"),
            "check": check_token,
            "vault": vault_token,
        }
        with open(VAULT_FILE, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

        # Dosya izinlerini kısıtla: sadece sahibi okuyup yazabilsin (POSIX; Windows'ta sessizce yok sayılır)
        try:
            os.chmod(VAULT_FILE, 0o600)
        except OSError:
            pass

    def _refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for idx, entry in enumerate(self.vault_data):
            masked = "•" * min(len(entry["password"]), 14)
            self.tree.insert(
                "", "end", iid=str(idx),
                values=(entry["platform"], entry["username"], masked),
            )

    def _save_to_vault(self):
        platform = self.platform_var.get().strip()
        username = self.username_var.get().strip()
        password = self.password_var.get().strip()

        if not platform or not username or not password:
            messagebox.showwarning(self.t("msg_missing_title"), self.t("msg_missing_body"))
            return

        self.vault_data.append({"platform": platform, "username": username, "password": password})
        self.save_vault()
        self._refresh_table()

        self.platform_var.set("")
        self.username_var.set("")
        self.password_var.set("")
        self._update_strength()

        messagebox.showinfo(self.t("msg_saved_title"), self.t("msg_saved_body").format(platform=platform))

    def _get_selected_index(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning(self.t("msg_no_selection_title"), self.t("msg_no_selection_body"))
            return None
        return int(selection[0])

    def _copy_selected(self):
        idx = self._get_selected_index()
        if idx is None:
            return
        password = self.vault_data[idx]["password"]
        self.root.clipboard_clear()
        self.root.clipboard_append(password)
        self.root.update()

        # Panoda süresiz kalmasın diye belirli bir süre sonra otomatik temizle.
        # Bir "token" ile, kullanıcı arada başka bir şey kopyalarsa onu silmeyiz.
        self._clipboard_token = password
        self.root.after(CLIPBOARD_CLEAR_MS, lambda tok=password: self._clear_clipboard_if_unchanged(tok))

        messagebox.showinfo(self.t("msg_copied_title"), self.t("msg_copied_body"))

    def _clear_clipboard_if_unchanged(self, token):
        if self._clipboard_token != token:
            return  # kullanıcı zaten panoya başka bir şey kopyalamış
        try:
            current = self.root.clipboard_get()
        except tk.TclError:
            current = None
        if current == token:
            self.root.clipboard_clear()
        self._clipboard_token = None

    def _delete_selected(self):
        idx = self._get_selected_index()
        if idx is None:
            return
        platform = self.vault_data[idx]["platform"]
        confirm = messagebox.askyesno(self.t("msg_confirm_title"), self.t("msg_confirm_body").format(platform=platform))
        if not confirm:
            return
        del self.vault_data[idx]
        self.save_vault()
        self._refresh_table()


def main():
    root = tk.Tk()
    app = PasswordManagerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()