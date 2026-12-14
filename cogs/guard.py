import discord
from discord.ext import commands
from collections import defaultdict
import time
import datetime

from config import (
    SPAM_INTERVAL, SPAM_LIMIT,
    PHOTO_INTERVAL, PHOTO_LIMIT,
    TIMEOUT_DURATION,
    LINK_PATTERN, INVITE_PATTERN,
    OWNER_IDS,
)
from utils import send_log, log_embed, has_permission

# ─── WARN VERİTABANI ──────────────────────────────────────────────────────────
warn_db: dict[int, dict[int, int]] = defaultdict(lambda: defaultdict(int))

# ─── SPAM TAKİP ───────────────────────────────────────────────────────────────
spam_tracker: dict[int, dict[int, list]] = defaultdict(lambda: defaultdict(list))

# ─── FOTOĞRAF TAKİP ───────────────────────────────────────────────────────────
photo_tracker: dict[int, dict[int, list]] = defaultdict(lambda: defaultdict(list))


class Guard(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    async def punish(self, message: discord.Message, reason: str):
        member = message.author
        guild  = message.guild

        if member.bot:
            return
        if member.guild_permissions.administrator and member.id not in OWNER_IDS:
            return

        guild_id = guild.id
        user_id  = member.id

        warn_db[guild_id][user_id] += 1
        warns = warn_db[guild_id][user_id]

        try:
            await message.delete()
        except (discord.Forbidden, discord.NotFound):
            pass

        if warns < 3:
            embed = log_embed(
                title="⚠️ Uyarı",
                color=discord.Color.yellow(),
                user=member,
                reason=reason,
                extra={"Toplam Uyarı": f"{warns}/5"}
            )
            try:
                await message.channel.send(
                    f"{member.mention} uyarıldı! ({warns}/5) — {reason}",
                    delete_after=5
                )
            except discord.Forbidden:
                pass
            await send_log(self.bot, embed, category="warn")

        elif warns < 5:
            duration = datetime.timedelta(minutes=TIMEOUT_DURATION)
            try:
                await member.timeout(duration, reason=reason)
            except discord.Forbidden:
                pass
            embed = log_embed(
                title="🔇 Timeout",
                color=discord.Color.orange(),
                user=member,
                reason=reason,
                extra={"Süre": f"{TIMEOUT_DURATION} dakika", "Toplam Uyarı": f"{warns}/5"}
            )
            try:
                await message.channel.send(
                    f"{member.mention} {TIMEOUT_DURATION} dakika susturuldu! ({warns}/5) — {reason}",
                    delete_after=5
                )
            except discord.Forbidden:
                pass
            await send_log(self.bot, embed, category="timeout")

        else:
            embed = log_embed(
                title="🔨 Ban",
                color=discord.Color.red(),
                user=member,
                reason=reason,
                extra={"Toplam Uyarı": f"{warns}/5"}
            )
            try:
                await member.send(
                    f"**{guild.name}** sunucusundan banlandınız.\nSebep: {reason}"
                )
            except discord.Forbidden:
                pass
            try:
                await member.ban(reason=reason, delete_message_days=0)
            except discord.Forbidden:
                pass
            await send_log(self.bot, embed, category="ban")

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        role = discord.utils.get(member.guild.roles, name="Normie")
        if role:
            try:
                await member.add_roles(role, reason="Otomatik rol: Normie")
            except discord.Forbidden:
                pass
        embed = discord.Embed(
            title="👋 Yeni Üye",
            color=discord.Color.green(),
            description=f"{member.mention} sunucuya katıldı."
        )
        embed.add_field(name="Verilen Rol", value=role.mention if role else "❌ Normie rolü bulunamadı")
        embed.set_thumbnail(url=member.display_avatar.url)
        embed.timestamp = datetime.datetime.utcnow()
        await send_log(self.bot, embed, category="genel")

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if not message.guild:
            return
        if message.author.bot:
            return

        member = message.author

        if INVITE_PATTERN.search(message.content):
            await self.punish(message, "Discord davet linki paylaşımı yasaktır.")
            return

        if LINK_PATTERN.search(message.content):
            await self.punish(message, "Link paylaşımı yasaktır.")
            return

        if message.attachments:
            now = time.time()
            guild_id = message.guild.id
            user_id  = member.id

            photo_tracker[guild_id][user_id].append(now)
            photo_tracker[guild_id][user_id] = [
                t for t in photo_tracker[guild_id][user_id]
                if now - t <= PHOTO_INTERVAL
            ]

            if len(photo_tracker[guild_id][user_id]) >= PHOTO_LIMIT:
                photo_tracker[guild_id][user_id].clear()
                await self.punish(message, f"{PHOTO_INTERVAL} saniyede {PHOTO_LIMIT} fotoğraf spam.")
                return

        content = message.content.strip().lower()
        if content:
            now = time.time()
            guild_id = message.guild.id
            user_id  = member.id

            spam_tracker[guild_id][user_id].append((content, now, message))
            spam_tracker[guild_id][user_id] = [
                (c, t, m) for c, t, m in spam_tracker[guild_id][user_id]
                if now - t <= SPAM_INTERVAL
            ]

            same_msgs = [
                (c, t, m) for c, t, m in spam_tracker[guild_id][user_id]
                if c == content
            ]

            if len(same_msgs) >= SPAM_LIMIT:
                for _, _, old_msg in same_msgs:
                    try:
                        await old_msg.delete()
                    except (discord.Forbidden, discord.NotFound):
                        pass
                spam_tracker[guild_id][user_id].clear()
                await self.punish(
                    message,
                    f"{SPAM_INTERVAL} saniyede {SPAM_LIMIT} kez aynı mesaj spam."
                )
                return


async def setup(bot: commands.Bot):
    await bot.add_cog(Guard(bot))
