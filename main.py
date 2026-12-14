import discord
from discord.ext import commands
import os
import threading
from dotenv import load_dotenv

from config import PREFIX, OWNER_IDS

load_dotenv()
TOKEN = os.getenv("TOKEN")

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(
    command_prefix=PREFIX,
    intents=intents,
    owner_ids=set(OWNER_IDS),
    help_command=None
)


@bot.event
async def on_ready():
    print(f"✅ {bot.user} olarak giriş yapıldı.")
    print(f"   Sunucu sayısı: {len(bot.guilds)}")
    print(f"   Dashboard: http://localhost:5000")
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.watching,
            name="sunucuyu koruyorum 🛡️"
        )
    )


@bot.command(name="help")
async def help_cmd(ctx: commands.Context):
    embed = discord.Embed(
        title="🛡️ Guard Bot Komutları",
        color=discord.Color.blurple()
    )
    embed.add_field(
        name="🔒 Moderasyon",
        value=(
            "`!warn @üye [sebep]` — Uyarı ver\n"
            "`!warns @üye` — Uyarıları göster\n"
            "`!clearwarn @üye` — Uyarıları sıfırla\n"
            "`!timeout @üye [dakika] [sebep]` — Timeout ver\n"
            "`!untimeout @üye` — Timeout kaldır\n"
            "`!kick @üye [sebep]` — Sunucudan at\n"
            "`!ban @üye [sebep]` — Banla\n"
            "`!unban <user_id>` — Unban et\n"
            "`!sil <1-100>` — Mesaj sil\n"
            "`!lock [#kanal] [sebep]` — Kanalı kilitle\n"
            "`!unlock [#kanal] [sebep]` — Kanal kilidini aç"
        ),
        inline=False
    )
    embed.add_field(
        name="🤖 Otomatik Koruma",
        value=(
            "• Spam engelleme (120sn içinde 2 aynı mesaj)\n"
            "• Fotoğraf spam engelleme (5sn içinde 3 fotoğraf)\n"
            "• Link engelleme\n"
            "• Discord davet linki engelleme\n"
            "• Ceza: Warn → Warn → Timeout → Timeout → Ban"
        ),
        inline=False
    )
    embed.set_footer(text="Yalnızca yöneticiler ve ownerlar kullanabilir.")
    await ctx.send(embed=embed)


async def main():
    # Web sunucusunu ayrı thread'de başlat
    from web.app import app, set_bot, run_web
    set_bot(bot)
    web_thread = threading.Thread(target=run_web, daemon=True)
    web_thread.start()

    async with bot:
        await bot.load_extension("cogs.guard")
        await bot.load_extension("cogs.moderation")
        await bot.start(TOKEN)


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
