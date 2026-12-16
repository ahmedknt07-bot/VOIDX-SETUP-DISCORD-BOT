"""VoidX setup bot.

Requires: python -m pip install -U discord.py
Enable the Server Members Intent in the Discord Developer Portal.
"""
import asyncio
import discord

TOKEN = input("Bot token: ").strip()
GUILD_ID = int(input("Server ID: ").strip())
RULES_ID = int(input("Rules channel ID: ").strip())
TEST_ID = int(input("Test account ID (aaliali): ").strip())

intents = discord.Intents.default()
intents.members = True
client = discord.Client(intents=intents)
setup_started = False


async def setup(guild: discord.Guild) -> None:
    rules = guild.get_channel(RULES_ID)
    if rules is None or not isinstance(rules, discord.TextChannel):
        print("Rules channel ما لقيتوش أو ماشي Text Channel. تأكد من ID.")
        return

    me = guild.me
    if me is None:
        print("ما قدرتش نحدد البوت داخل السيرفر.")
        return
    if not me.guild_permissions.manage_roles or not me.guild_permissions.manage_channels:
        print("البوت خاصو Manage Roles و Manage Channels.")
        return

    everyone = guild.default_role
    role = discord.utils.get(guild.roles, name="✅ Verified")
    if role is None:
        role = await guild.create_role(name="✅ Verified", reason="VoidX verification setup")

    if role >= me.top_role:
        print("طلع رتبة البوت فوق رتبة ✅ Verified من Server Settings > Roles.")
        return

    # Keep Verified restricted by default. Access is granted per public channel only.
    role_perms = role.permissions
    if role_perms.view_channel:
        role_perms.view_channel = False
        await role.edit(permissions=role_perms, reason="Prevent global access to private channels")

    print("واش نعطي Verified للأعضاء اللي كاينين دابا (بلا حساب التيست)؟")
    if input("OUI / NON: ").strip().upper() == "OUI":
        async for member in guild.fetch_members(limit=None):
            if member.id != TEST_ID and role not in member.roles:
                await member.add_roles(role, reason="Existing member verification opt-in")
        print("الأعضاء خداو Verified")

    voice = discord.utils.get(guild.voice_channels, name="🔊 Verification")
    if voice is None:
        voice = await guild.create_voice_channel("🔊 Verification")

    await voice.set_permissions(everyone, view_channel=True, connect=True, reason="Verification voice access")
    await rules.set_permissions(
        everyone,
        view_channel=True,
        send_messages=False,
        read_message_history=True,
        reason="Keep rules readable but not writable by everyone",
    )
    await rules.set_permissions(role, view_channel=True, reason="Verified can view rules")

    # Use the local cache: fetch_channels() can crash on newer Discord channel
    # types that this installed discord.py version does not recognize (type 20).
    # Unsupported channel types are skipped safely by this library version.
    channels = list(guild.channels)

    # Snapshot public channels BEFORE changing @everyone's server-wide permission.
    # On reruns, channels previously opened to Verified remain identifiable by their
    # explicit Verified allow. Explicitly private channels are never opened.
    public_ids = set()
    for channel in channels:
        if channel.id in (rules.id, voice.id):
            continue
        everyone_overwrite = channel.overwrites_for(everyone)
        verified_overwrite = channel.overwrites_for(role)
        # A previous run of the old script may already have set @everyone=False
        # on public channels. Treat those as public only when Verified has the
        # matching explicit allow; otherwise preserve the private channel.
        if everyone_overwrite.view_channel is False and verified_overwrite.view_channel is not True:
            continue
        if channel.permissions_for(everyone).view_channel or verified_overwrite.view_channel is True:
            public_ids.add(channel.id)

    # Hide channels from @everyone globally; public channels below get a per-channel
    # Verified allow. Verified itself has no global View Channel permission.
    everyone_perms = everyone.permissions
    if everyone_perms.view_channel:
        everyone_perms.view_channel = False
        await everyone.edit(permissions=everyone_perms, reason="Require verification to view server channels")

    for channel in channels:
        if channel.id not in public_ids:
            continue
        try:
            allowed = channel.overwrites_for(role)
            allowed.view_channel = True
            await channel.set_permissions(role, overwrite=allowed, reason="Allow Verified in public channel")
            hidden = channel.overwrites_for(everyone)
            hidden.view_channel = False
            await channel.set_permissions(everyone, overwrite=hidden, reason="Hide channel from unverified members")
            print("تخبات على غير Verified:", channel.name)
        except discord.HTTPException as error:
            print(f"مشكل فـ {channel.name}: {error}")

    # URL buttons open the verification voice channel; a moderator still verifies members.
    # Build the channel URL directly: voice channels do not reliably expose jump_url.
    voice_url = f"https://discord.com/channels/{guild.id}/{voice.id}"

    posted = False
    async for message in rules.history(limit=50):
        if (
            message.author == client.user
            and message.content.startswith("**قوانين VoidX**")
        ):
            posted = True
            break

    if not posted:
        view = discord.ui.View()
        view.add_item(
            discord.ui.Button(
                label="✅ موافق، ديني للفيريفيكيشن",
                url=voice_url,
            )
        )
        await rules.send(
            "**قوانين VoidX**\n"
            "• احترم كاع الناس\n"
            "• ممنوع السبان والعنصرية\n"
            "• ممنوع spam والإشهار\n"
            "• ممنوع المحتوى +18\n"
            "• سمع للمودريتورز\n\n"
            "إلا موافق، برك على الزر، دخل للـ voice وتسنى المودريتور.",
            view=view,
        )

    await asyncio.sleep(2)
    try:
        tester = await guild.fetch_member(TEST_ID)
    except discord.NotFound:
        print("حساب التيست ما كاينش فالسيرفر. دخلو من بعد وجرب.")
        return

    if role in tester.roles:
        await tester.remove_roles(role, reason="Keep test account unverified")
        tester = await guild.fetch_member(TEST_ID)

    print("\nRoles ديال التيست:", [r.name for r in tester.roles[1:]] or "حتى واحد")
    for channel in channels:
        if channel.id in (rules.id, voice.id):
            continue
        if channel.permissions_for(tester).view_channel:
            print(f"مازال كيبان لحساب التيست: {channel.name}")
    print("\nسالينا!")


@client.event
async def on_ready():
    global setup_started
    if setup_started:
        return
    setup_started = True
    try:
        guild = client.get_guild(GUILD_ID)
        if guild is None:
            print("البوت ما كاينش فالسيرفر، ولا ID غالط.")
            return
        await setup(guild)
    except discord.Forbidden as error:
        print(f"Discord رفض الصلاحيات: {error}")
    except discord.HTTPException as error:
        print(f"Discord API error: {error}")
    finally:
        await client.close()


client.run(TOKEN)
