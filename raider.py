import discord
from discord.ext import commands
from discord import app_commands
import os
import json
from colorama import init, Fore, Style

init(autoreset=True)

def save_token(token):
    with open("token.json", "w") as file:
        json.dump({"TOKEN": token}, file)

def load_token():
    try:
        with open("token.json", "r") as file:
            data = json.load(file)
            return data.get("TOKEN")
    except FileNotFoundError:
        print(Fore.RED + "Error: token.json not found.")
        return None
    except json.JSONDecodeError:
        print(Fore.RED + "Error: Invalid JSON format in token.json.")
        return None

def display_logo():
    logo = '''
█░█ █▀█ █░░ ▀█▀ █▀▀ █▄▀
▀▄▀ █▄█ █▄▄ ░█░ ██▄ █░█
'''
    os.system('cls' if os.name == 'nt' else 'clear')
    print(Fore.BLUE + logo)

def display_status(connected):
    if connected:
        print(Fore.GREEN + "Status: Connected")
    else:
        print(Fore.RED + "Status: Disconnected")

def token_management():
    os.system('cls' if os.name == 'nt' else 'clear')
    print(Fore.CYAN + "Welcome to the bot token management!\n")
    print("1. Set new token")
    print("2. Load previous token")
    print()

    choice = input(Fore.YELLOW + "Choose an option (1, 2): ")

    if choice == "1":
        new_token = input(Fore.GREEN + "Enter the new token: ")
        save_token(new_token)
        print(Fore.GREEN + "Token successfully set!")
        return new_token
    elif choice == "2":
        token = load_token()
        if token:
            print(Fore.GREEN + f"Previous token loaded: {token}")
            return token
        else:
            print(Fore.RED + "No token found.")
            return None
    else:
        print(Fore.RED + "Invalid choice. Please try again.")
        return None

intents = discord.Intents.default()
intents.messages = True
intents.message_content = True
intents.typing = False
intents.presences = False

bot = commands.Bot(command_prefix="!", intents=intents)

# --- Liste des serveurs à CONSERVER (le bot ne quittera jamais ceux-ci) ---
WHITELIST_GUILD_IDS = {
    595317990191398933,
    1038108273703919746,
    1359544954044551290,
    1284581928254701718,
    842905576149483560,
    1213541458368536576,
    427943983000453140,
    574217343635554305,
}

# Mise à True pour quitter automatiquement les serveurs hors liste au démarrage
AUTO_LEAVE_ON_START = False

async def leave_other_guilds():
    """Quitte tous les serveurs où le bot est présent, sauf ceux de la liste blanche."""
    left = []
    failed = []
    for guild in bot.guilds:
        if guild.id in WHITELIST_GUILD_IDS:
            continue
        try:
            await guild.leave()
            left.append(f"{guild.name} ({guild.id})")
        except Exception as e:
            failed.append(f"{guild.name} ({guild.id}) : {e}")
    return left, failed

class SpamButton(discord.ui.View):
    def __init__(self, message):
        super().__init__()
        self.message = message

    @discord.ui.button(label="Spam", style=discord.ButtonStyle.red)
    async def spam_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        for _ in range(5):
            await interaction.followup.send(self.message)

@bot.tree.command(name="spamraid", description="Send a message and generate a button to spam")
@app_commands.describe(message="The message you want to spam")
async def spamraid(interaction: discord.Interaction, message: str):
    view = SpamButton(message)
    await interaction.response.send_message(f"SPAM TEXT  : {message}", view=view, ephemeral=True)

# --- Nouvelle commande : affiche les infos d'un utilisateur ---
@bot.tree.command(name="userinfo", description="Affiche les informations d'un utilisateur")
@app_commands.describe(user="L'utilisateur dont tu veux voir les infos (optionnel)")
async def userinfo(interaction: discord.Interaction, user: discord.User | None = None):
    user = user or interaction.user
    embed = discord.Embed(
        title=f"Infos de {user.display_name}",
        color=discord.Color.blue()
    )
    embed.add_field(name="Nom d'utilisateur", value=user.name, inline=False)
    embed.add_field(name="ID", value=user.id, inline=False)
    embed.add_field(name="Bot ?", value="✅ Oui" if user.bot else "❌ Non", inline=False)
    embed.add_field(name="Compte créé le", value=f"<t:{int(user.created_at.timestamp())}:F>", inline=False)
    if isinstance(user, discord.Member):
        roles = ", ".join(r.name for r in user.roles if r.name != "@everyone")
        embed.add_field(name="Rôles", value=roles or "Aucun", inline=False)
        embed.add_field(name="Serveur depuis", value=f"<t:{int(user.joined_at.timestamp())}:F>" if user.joined_at else "Inconnu", inline=False)
    await interaction.response.send_message(embed=embed)

# --- Nouvelle commande : ping / test de latency ---
@bot.tree.command(name="ping", description="Vérifie la latence du bot")
async def ping(interaction: discord.Interaction):
    latency_ms = round(bot.latency * 1000)
    await interaction.response.send_message(f"🏓 Pong ! Latence : {latency_ms} ms")

@bot.event
async def on_ready():
    display_logo()
    display_status(True)
    print("Connected as " + Fore.YELLOW + f"{bot.user}")

    try:
        await bot.tree.sync()
        print(Fore.GREEN + "Commands successfully synchronized.")
    except Exception as e:
        display_status(False)
        print(Fore.RED + f"Error during synchronization: {e}")

if __name__ == "__main__":
    TOKEN = token_management()
    if TOKEN:
        try:
            bot.run(TOKEN)
        except discord.errors.LoginFailure:
            print(Fore.RED + "Can't connect to token. Please check your token.")
            input(Fore.YELLOW + "Press Enter to go back to the menu...")
            TOKEN = token_management()
            if TOKEN:
                bot.run(TOKEN)
        except Exception as e:
            print(Fore.RED + f"An unexpected error occurred: {e}")
            input(Fore.YELLOW + "Press Enter to restart the menu...")
            TOKEN = token_management()
            if TOKEN:
                bot.run(TOKEN)
    else:
        print(Fore.RED + "❌ Error: Unable to load or set a token.")
