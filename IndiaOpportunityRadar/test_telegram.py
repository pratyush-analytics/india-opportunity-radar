
import asyncio
import os

from dotenv import load_dotenv
from telegram import Bot

load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")


async def main():
    if not TOKEN or TOKEN == "paste_your_token_here":
        print("Token missing. Please check your .env file.")
        return

    try:
        async with Bot(TOKEN) as bot:
            me = await bot.get_me()
            print("Telegram connection successful!")
            print(f"Bot username: @{me.username}")

    except Exception as error:
        print("Connection failed. Check your token and internet connection.")
        print(f"Error type: {type(error).__name__}")


if __name__ == "__main__":
    asyncio.run(main())
