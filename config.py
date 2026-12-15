# ─── OWNER ID'LERİ ───────────────────────────────────────────────────────────
OWNER_IDS = [
    1221393411941077052,
    1252767827639664681,
    1536668260811153442,
    910249425211904030,
    1395754681845678174,
    1020722802145378375,
    805125704265367604,
]

# ─── PREFIX ───────────────────────────────────────────────────────────────────
PREFIX = "!"

# ─── SPAM AYARLARI ────────────────────────────────────────────────────────────
# Kaç saniye içinde kaç aynı mesaj → spam
SPAM_INTERVAL   = 120   # saniye
SPAM_LIMIT      = 4     # aynı mesaj sayısı

# ─── FOTOĞRAF SPAM AYARLARI ───────────────────────────────────────────────────
PHOTO_INTERVAL  = 5     # saniye
PHOTO_LIMIT     = 3     # fotoğraf sayısı

# ─── CEZA SİSTEMİ ─────────────────────────────────────────────────────────────
TIMEOUT_DURATION = 15   # dakika  → 3. warn'da uygulanır
# 5. warn'da ban

# ─── REGEX PATTERNLERİ ────────────────────────────────────────────────────────
import re

# Genel URL/link
LINK_PATTERN = re.compile(
    r"(https?://|www\.)\S+",
    re.IGNORECASE
)

# Discord davet linkleri
INVITE_PATTERN = re.compile(
    r"(discord\.gg/|discord\.com/invite/|discordapp\.com/invite/)\S+",
    re.IGNORECASE
)
