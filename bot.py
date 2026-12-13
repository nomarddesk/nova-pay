import os
import logging
from pyrogram import Client, filters
from pyrogram.types import ChatJoinRequest, InlineKeyboardMarkup, InlineKeyboardButton

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")
BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID")
REGISTER_URL = os.getenv("REGISTER_URL")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID") # Add this to Railway!

app = Client("NovaPayBot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)

# 1. Approve immediately and send registration link
@app.on_chat_join_request()
async def handle_join_request(client: Client, request: ChatJoinRequest):
    user = request.from_user
    logger.info(f"Join request from {user.id} (@{user.username})")

    # A. Approve the user immediately
    try:
        await client.approve_chat_join_request(chat_id=CHANNEL_ID, user_id=user.id)
        logger.info(f"Approved {user.id}")
    except Exception as e:
        logger.error(f"Failed to approve {user.id}: {e}")

    # B. Send message with link and ask for ID
    try:
        text = (
            f"Welcome to Nova Pay, {user.first_name}!\n\n"
            "✅ You have been approved to join the channel.\n\n"
            "Please click the button below to register on our platform. "
            "**After successful registration, please reply to this message with your registered ID.**"
        )
        
        # Button for the registration link
        keyboard = InlineKeyboardMarkup(
            [[InlineKeyboardButton("📝 Register Now", url=REGISTER_URL)]]
        )
        
        await client.send_message(chat_id=user.id, text=text, reply_markup=keyboard)
    except Exception as e:
        # If this fails, the user hasn't started the bot. 
        logger.error(f"Could not DM user {user.id}: {e}")

# 2. Handler to catch the submitted ID
@app.on_message(filters.private & filters.text & ~filters.command(["start", "help"]))
async def handle_id_submission(client: Client, message):
    user = message.from_user
    submitted_id = message.text

    # Forward the ID to your admin account
    if ADMIN_CHAT_ID:
        try:
            await client.send_message(
                chat_id=ADMIN_CHAT_ID, 
                text=f"📥 **New ID Submission**\n\nUser: {user.first_name} (@{user.username})\nUser ID: `{user.id}`\nSubmitted ID: `{submitted_id}`"
            )
        except Exception as e:
            logger.error(f"Failed to forward ID to admin: {e}")

    # Reply to the user with confirmation and the Customer Support button
    support_keyboard = InlineKeyboardMarkup(
        [[InlineKeyboardButton("💬 Contact Customer Care", url="https://t.me/novapacsr")]]
    )
    
    await message.reply_text(
        "✅ **Thank you!** Your ID has been received successfully.\n\n"
        "This is our customer support executive. Contact them for further help.",
        reply_markup=support_keyboard
    )

if __name__ == "__main__":
    app.run()
