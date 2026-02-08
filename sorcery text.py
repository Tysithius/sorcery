import discord
import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import quote_plus

DISCORD_TOKEN = "YOUR_DISCORD_BOT_TOKEN_HERE"

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

CARD_PATTERN = re.compile(r"[[(.*?)]]")

def fetch_card_image(card_name: str):
    # Search Curiosa cards
    search_url = f"https://curiosa.io/cards?search={quote_plus(card_name)}"
    response = requests.get(search_url, timeout=10)

    if response.status_code != 200:
        return None

    soup = BeautifulSoup(response.text, "html.parser")

    # Find the first card result
    card_link = soup.select_one("a[href^='/cards/']")
    if not card_link:
        return None

    card_url = "https://curiosa.io/" + card_link["href"]

    # Load card page
    card_page = requests.get(card_url, timeout=10)
    if card_page.status_code != 200:
        return None

    card_soup = BeautifulSoup(card_page.text, "html.parser")

    # Locate card image
    image = card_soup.select_one("img")
    if not image or not image.get("src"):
        return None

    image_url = image["src"]

    # Ensure absolute URL
    if image_url.startswith("/"):
        image_url = "https://curiosa.io/" + image_url

    return image_url


@client.event
async def on_ready():
    print(f"Logged in as {client.user}")


@client.event
async def on_message(message):
    if message.author.bot:
        return

    matches = CARD_PATTERN.findall(message.content)
    if not matches:
        return

    for card_name in matches:
        await message.channel.typing()

        image_url = fetch_card_image(card_name.strip())

        if image_url:
            embed = discord.Embed(
                title=card_name,
                url=image_url
            )
            embed.set_image(url=image_url)
            await message.channel.send(embed=embed)
        else:
            await message.channel.send(
                f"⚠️ Couldn't find art for {card_name}."
            )


client.run(DISCORD_TOKEN)