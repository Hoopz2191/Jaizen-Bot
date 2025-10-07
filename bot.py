import discord, asyncio, logging, os
from discord.ext import commands
from discord import app_commands

logging.basicConfig(level=logging.INFO)
intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    await bot.change_presence(activity=discord.Game(name="Jaizen V1.0"))
    print(f"[INFO] ✅ Logged in as {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"[INFO] ✅ Synced {len(synced)} commands")
    except Exception as e:
        logging.error(f"Sync failed: {e}")

@bot.tree.command(name="embed", description="Create an embed with optional image")
@app_commands.describe(title="Embed title", description="Embed description", image="Attach an image file")
async def embed(interaction: discord.Interaction, title: str, description: str, image: discord.Attachment = None):
    try:
        embed = discord.Embed(title=title, description=description, color=discord.Color.yellow())
        if image and image.content_type and image.content_type.startswith("image/"):
            embed.set_image(url=image.url)
        
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        logging.error(e)
        await interaction.response.send_message(f"Error: {e}", ephemeral=True)

@bot.tree.command(name="verify", description="Create the verification panel")
@app_commands.describe(channel="Channel to send the verification panel to")
async def verify(interaction: discord.Interaction, channel: discord.TextChannel = None):
    await interaction.response.defer(ephemeral=True)
    try:
        target_channel = channel or interaction.channel
        embed = discord.Embed(
            title="Welcome to Jaizen V1.0!",
            description=(
                "To gain full access to our channels, please verify your account by pressing the button below.\n\n"
                "**Steps:**\n"
                "1️⃣ Press **Verify** below.\n"
                "2️⃣ Wait a moment for confirmation.\n"
                "3️⃣ Once verified, you'll get access to all member-only channels.\n\n"
                "If you encounter any issues, please contact a staff member."
            ),
            color=discord.Color.yellow()
        )
        view = discord.ui.View(timeout=None)

        async def verify_callback(i: discord.Interaction):
            await i.response.defer(ephemeral=True)
            member = i.user
            guild = i.guild
            verified_role = discord.utils.get(guild.roles, name="Verified")
            members_role = discord.utils.get(guild.roles, name="Members")
            unverified_role = discord.utils.get(guild.roles, name="Unverified")
            try:
                if verified_role and verified_role in member.roles:
                    await i.followup.send("✅ You're already verified!", ephemeral=True)
                    return
                if verified_role:
                    await member.add_roles(verified_role)
                if members_role:
                    await member.add_roles(members_role)
                if unverified_role and unverified_role in member.roles:
                    await member.remove_roles(unverified_role)
                await i.followup.send("✅ You have been verified successfully!", ephemeral=True)
            except Exception as e:
                logging.error(e)
                await i.followup.send(f"Verification failed: {e}", ephemeral=True)

        button = discord.ui.Button(label="Verify", style=discord.ButtonStyle.success)
        button.callback = verify_callback
        view.add_item(button)
        await target_channel.send(embed=embed, view=view)
        await interaction.followup.send(f"✅ Verification panel sent to {target_channel.mention}", ephemeral=True)
    except Exception as e:
        logging.error(e)
        await interaction.followup.send(f"Error: {e}", ephemeral=True)

@bot.tree.command(name="purge", description="Delete messages")
@app_commands.describe(amount="Number of messages to delete")
async def purge(interaction: discord.Interaction, amount: int):
    await interaction.response.defer(ephemeral=True)
    try:
        if not interaction.user.guild_permissions.manage_messages:
            await interaction.followup.send("❌ You don't have permission.", ephemeral=True)
            return
        deleted = await interaction.channel.purge(limit=amount)
        await interaction.followup.send(f"✅ Deleted {len(deleted)} messages.", ephemeral=True)
    except Exception as e:
        logging.error(e)
        await interaction.followup.send(f"Error: {e}", ephemeral=True)

async def stay_alive():
    while True:
        await asyncio.sleep(300)
        logging.info("🟢 Bot is alive...")

async def main():
    asyncio.create_task(stay_alive())
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        logging.error("❌ DISCORD_TOKEN environment variable not set!")
        return
    await bot.start(token)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as e:
        logging.error(f"Fatal error: {e}")
