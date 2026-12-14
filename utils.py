import discord
import os
from datetime import datetime


async def get_log_channel(bot) -> discord.TextChannel | None:
    """Log kanalını döner. Bulamazsa None."""
    log_id = os.getenv("LOG_CHANNEL_ID", "")
    if not log_id.isdigit():
        return None
    return bot.get_channel(int(log_id))


async def send_log(bot, embed: discord.Embed, category: str = "genel"):
    """Log kanalına embed gönderir ve web log geçmişine ekler."""
    # Discord kanalına gönder
    channel = await get_log_channel(bot)
    if channel:
        try:
            await channel.send(embed=embed)
        except discord.Forbidden:
            pass

    # Web dashboard log geçmişine ekle
    try:
        from web.app import log_history
        desc = ""
        if embed.fields:
            parts = []
            for field in embed.fields:
                parts.append(f"{field.name}: {field.value}")
            desc = " | ".join(parts)
        log_history.append({
            "time":     datetime.utcnow().strftime("%d.%m.%Y %H:%M"),
            "title":    embed.title or "Log",
            "desc":     desc[:150],
            "category": category,  # warn, timeout, ban, kick, lock, genel
        })
        # Maksimum 500 kayıt tut
        if len(log_history) > 500:
            log_history.pop(0)
    except Exception:
        pass


def log_embed(
    title: str,
    color: discord.Color,
    user: discord.Member,
    reason: str,
    extra: dict = None
) -> discord.Embed:
    """Standart log embed'i oluşturur."""
    embed = discord.Embed(
        title=title,
        color=color,
        timestamp=datetime.utcnow()
    )
    embed.add_field(name="Kullanıcı", value=f"{user} (`{user.id}`)", inline=False)
    embed.add_field(name="Sebep", value=reason, inline=False)
    if extra:
        for k, v in extra.items():
            embed.add_field(name=k, value=str(v), inline=True)
    embed.set_thumbnail(url=user.display_avatar.url)
    return embed


def has_permission(member: discord.Member, bot_owner_ids: list[int]) -> bool:
    """Yönetici izni veya owner ID kontrolü."""
    if member.id in bot_owner_ids:
        return True
    if member.guild_permissions.administrator:
        return True
    return False
