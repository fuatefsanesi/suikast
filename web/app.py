from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import check_password_hash
from functools import wraps
import sys
import os

# Proje kökünü path'e ekle (config ve cogs'a erişmek için)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from web.users import USERS

app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = "guard-bot-super-secret-2024-xK9mP2"

# ─── BOT VERİLERİNE ERİŞİM ────────────────────────────────────────────────────
# Bu değişkenler main.py tarafından dışarıdan set edilir
bot_ref = None
log_history = []   # (zaman, başlık, açıklama) listesi — guard.py logları buraya yazar


def set_bot(bot):
    global bot_ref
    bot_ref = bot


# ─── GİRİŞ GEREKTİREN DECORATOR ──────────────────────────────────────────────
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "username" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


# ─── GİRİŞ ───────────────────────────────────────────────────────────────────
@app.route("/", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if username in USERS and check_password_hash(USERS[username], password):
            session["username"] = username
            return redirect(url_for("dashboard"))
        else:
            error = "Kullanıcı adı veya şifre hatalı."
    return render_template("login.html", error=error)


# ─── ÇIKIŞ ───────────────────────────────────────────────────────────────────
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ─── DASHBOARD ────────────────────────────────────────────────────────────────
@app.route("/dashboard")
@login_required
def dashboard():
    stats = get_stats()
    return render_template("dashboard.html",
                           username=session["username"],
                           stats=stats,
                           logs=list(reversed(log_history[-50:])))


# ─── WARNLAR ─────────────────────────────────────────────────────────────────
@app.route("/warns")
@login_required
def warns_page():
    warn_data = get_warn_data()
    return render_template("warns.html",
                           username=session["username"],
                           warn_data=warn_data)


# ─── YARDIMCI: İSTATİSTİKLER ──────────────────────────────────────────────────
def get_stats():
    if bot_ref is None:
        return {"guilds": 0, "members": 0, "online": False, "bot_name": "Yükleniyor..."}
    total_members = sum(g.member_count for g in bot_ref.guilds)
    return {
        "guilds": len(bot_ref.guilds),
        "members": total_members,
        "online": not bot_ref.is_closed(),
        "bot_name": str(bot_ref.user) if bot_ref.user else "Bilinmiyor",
        "latency": round(bot_ref.latency * 1000, 1),
    }


# ─── YARDIMCI: WARN VERİSİ ────────────────────────────────────────────────────
def get_warn_data():
    if bot_ref is None:
        return []
    try:
        from cogs.guard import warn_db
    except ImportError:
        return []

    result = []
    for guild in bot_ref.guilds:
        guild_warns = warn_db.get(guild.id, {})
        for user_id, count in guild_warns.items():
            if count > 0:
                member = guild.get_member(user_id)
                name = str(member) if member else f"ID: {user_id}"
                result.append({
                    "guild": guild.name,
                    "user": name,
                    "user_id": user_id,
                    "warns": count,
                })
    result.sort(key=lambda x: x["warns"], reverse=True)
    return result


# ─── LOG SAYFASI ─────────────────────────────────────────────────────────────
CATEGORY_TITLES = {
    "warn":    "⚠️ Warn Logları",
    "timeout": "🔇 Timeout Logları",
    "ban":     "🔨 Ban Logları",
    "kick":    "👢 Kick Logları",
    "lock":    "🔒 Kilit Logları",
    "genel":   "📋 Genel Loglar",
}

@app.route("/logs")
@login_required
def logs_page():
    category = request.args.get("category", "genel")
    filtered = [l for l in log_history if l.get("category") == category]
    title = CATEGORY_TITLES.get(category, "Loglar")
    return render_template("logs.html",
                           username=session["username"],
                           logs=list(reversed(filtered[-100:])),
                           title=title)


# ─── BOT DURUMU ──────────────────────────────────────────────────────────────
# Mevcut durum ayarları
current_status = {
    "status": "online",
    "activity_type": "watching",
    "activity_text": "sunucuyu koruyor 🛡️",
}

@app.route("/status", methods=["GET", "POST"])
@login_required
def status_page():
    success = None
    error = None

    if request.method == "POST":
        status       = request.form.get("status", "online")
        activity_type = request.form.get("activity_type", "watching")
        activity_text = request.form.get("activity_text", "").strip()

        if not activity_text:
            error = "Aktivite metni boş olamaz."
        elif bot_ref is None:
            error = "Bot henüz hazır değil."
        else:
            import discord
            import asyncio

            status_map = {
                "online":    discord.Status.online,
                "idle":      discord.Status.idle,
                "dnd":       discord.Status.dnd,
                "invisible": discord.Status.invisible,
            }
            activity_map = {
                "watching":  discord.ActivityType.watching,
                "playing":   discord.ActivityType.playing,
                "listening": discord.ActivityType.listening,
                "competing": discord.ActivityType.competing,
            }

            async def change_presence():
                await bot_ref.change_presence(
                    status=status_map.get(status, discord.Status.online),
                    activity=discord.Activity(
                        type=activity_map.get(activity_type, discord.ActivityType.watching),
                        name=activity_text
                    )
                )

            future = asyncio.run_coroutine_threadsafe(change_presence(), bot_ref.loop)
            try:
                future.result(timeout=5)
                current_status["status"] = status
                current_status["activity_type"] = activity_type
                current_status["activity_text"] = activity_text
                success = "Bot durumu güncellendi!"
            except Exception as e:
                error = f"Hata: {e}"

    return render_template("status.html",
                           username=session["username"],
                           current=current_status,
                           success=success,
                           error=error)


def run_web():
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False, use_reloader=False)
