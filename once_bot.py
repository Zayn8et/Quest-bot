import discord
from discord.ext import commands

# ==================== الإعدادات ====================
TOKEN = "YOUR_BOT_TOKEN_HERE"          # توكن البوت حقك
SOURCE_BOT_ID = 1234567890123456789    # ID البوت اللي تبي تنسخ رسايله
SERVER_IMAGE_URL = "https://cdn.discordapp.com/attachments/1121145615502561280/1501209650207653888/T401777976378749.png?ex=69fd382f&is=69fbe6af&hm=c57ed9517bab9f9eb0bb642f8d3590022d8cd3547f84d031b88079b6d435b848&"
# ====================================================

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)

target_channel_id = None


@bot.event
async def on_ready():
    print(f"✅ البوت شغال: {bot.user}")
    print(f"👀 يراقب رسايل البوت ID: {SOURCE_BOT_ID}")
    if target_channel_id:
        print(f"📢 ينشر في القناة ID: {target_channel_id}")
    else:
        print("⚠️ ما تم تحديد قناة بعد — استخدم: !setchannel #القناة")


# ── أمر تحديد القناة ──────────────────────────────
@bot.command(name="setchannel")
@commands.has_permissions(administrator=True)
async def set_channel(ctx, channel: discord.TextChannel = None):
    """
    تحديد القناة اللي تنشر فيها الرسايل
    الاستخدام: !setchannel #القناة
    أو: !setchannel  (يحدد القناة الحالية)
    """
    global target_channel_id

    if channel is None:
        channel = ctx.channel

    target_channel_id = channel.id

    embed = discord.Embed(
        title="✅ تم تحديد قناة النشر",
        description=f"رسايل البوت راح تنشر في {channel.mention}",
        color=0x4B0082
    )
    embed.set_thumbnail(url=SERVER_IMAGE_URL)
    embed.set_footer(text="Oncè Bot • نظام النشر التلقائي")
    await ctx.send(embed=embed)
    print(f"📢 تم تحديد القناة: #{channel.name} ({channel.id})")


# ── أمر الحالة ────────────────────────────────────
@bot.command(name="status")
async def status(ctx):
    """عرض حالة البوت"""
    embed = discord.Embed(title="📊 حالة البوت", color=0x4B0082)
    embed.add_field(name="🤖 البوت المراقَب", value=f"`{SOURCE_BOT_ID}`", inline=False)

    if target_channel_id:
        ch = bot.get_channel(target_channel_id)
        val = ch.mention if ch else f"ID: {target_channel_id}"
        embed.add_field(name="📢 قناة النشر", value=val, inline=False)
        embed.add_field(name="الحالة", value="🟢 يعمل", inline=False)
    else:
        embed.add_field(name="📢 قناة النشر", value="❌ لم تُحدد بعد\nاستخدم `!setchannel #القناة`", inline=False)
        embed.add_field(name="الحالة", value="🔴 في انتظار تحديد القناة", inline=False)

    embed.set_thumbnail(url=SERVER_IMAGE_URL)
    embed.set_footer(text="Oncè Bot • نظام النشر التلقائي")
    await ctx.send(embed=embed)


# ── استقبال الرسايل ───────────────────────────────
@bot.event
async def on_message(message):
    # تجاهل رسايل البوت نفسه
    if message.author == bot.user:
        await bot.process_commands(message)
        return

    # فقط رسايل البوت المحدد
    if message.author.id != SOURCE_BOT_ID:
        await bot.process_commands(message)
        return

    if not target_channel_id:
        print("⚠️ وصلت رسالة من البوت المراقَب لكن القناة ما تحددت!")
        return

    target_channel = bot.get_channel(target_channel_id)
    if not target_channel:
        print(f"❌ ما قدرت أوصل للقناة: {target_channel_id}")
        return

    try:
        if message.embeds:
            orig = message.embeds[0]

            embed = discord.Embed(color=orig.color if orig.color else 0x4B0082)

            if orig.title:
                embed.title = orig.title
            if orig.description:
                embed.description = orig.description
            if orig.url:
                embed.url = orig.url

            for field in orig.fields:
                embed.add_field(name=field.name, value=field.value, inline=field.inline)

            # صورة السيرفر دايماً كـ thumbnail
            embed.set_thumbnail(url=SERVER_IMAGE_URL)

            # الصورة الكبيرة من الرسالة الأصلية إن وجدت
            if orig.image:
                embed.set_image(url=orig.image.url)

            if orig.footer:
                embed.set_footer(text=orig.footer.text)

            await target_channel.send(embed=embed)

        else:
            # رسالة نصية عادية
            embed = discord.Embed(
                description=message.content,
                color=0x4B0082
            )
            embed.set_thumbnail(url=SERVER_IMAGE_URL)
            embed.set_footer(text="Oncè Bot • نظام النشر التلقائي")
            await target_channel.send(embed=embed)

        print(f"✅ نُشرت رسالة من [{message.guild.name} / #{message.channel.name}] ← #{target_channel.name}")

    except Exception as e:
        print(f"❌ خطأ في النشر: {e}")

    await bot.process_commands(message)


bot.run(TOKEN)
