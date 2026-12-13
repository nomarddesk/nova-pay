import os
import logging
from pyrogram import Client, filters
from pyrogram.types import ChatJoinRequest, InlineKeyboardMarkup, InlineKeyboardButton

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Get credentials from Environment Variables (for Railway)
API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")
BOT_TOKEN = os.getenv("BOT_TOKEN")

# Your channel ID and the registration URL
CHANNEL_ID = os.getenv("CHANNEL_ID")  # e.g., -1001234567890
REGISTER_URL = os.getenv("REGISTER_URL") # e.g., https://your-site.com/register

app = Client(
    "NovaPayBot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN
)

# 1. Handler for new join requests
@app.on_chat_join_request()
async def handle_join_request(client: Client, request: ChatJoinRequest):
    user = request.from_user
    logger.info(f"Join request from {user.id} (@{user.username})")

    try:
        # The welcome message with the inline registration button
        text = (
            f"Welcome to Nova Pay, {user.first_name}!\n\n"
            "We offer fast transaction services with a USDT exchange rate of 112. "
            "Up to 4% (based on Indian Rupee) is possible.\n\n"
            "To complete your registration and get approved, please click the button below:"
        )

        # Create the inline button with the deep link
        bot_username = (await client.get_me()).username
        deep_link = f"https://t.me/{bot_username}?start=reg_{user.id}"
        
        keyboard = InlineKeyboardMarkup(
            [[InlineKeyboardButton("✅ Register Now", url=deep_link)]]
        )

        await client.send_message(chat_id=user.id, text=text, reply_markup=keyboard)
    except Exception as e:
        logger.error(f"Could not send message to {user.id}: {e}")

# 2. Handler for the /start command (triggered when the button is clicked)
@app.on_message(filters.command("start") & filters.private)
async def handle_start(client: Client, message):
    # Check if the start command contains a payload (our user ID)
    if len(message.command) > 1 and message.command[1].startswith("reg_"):
        user_id = int(message.command[1].replace("reg_", ""))
        
        try:
            # Approve the join request using the user ID from the payload
            await client.approve_chat_join_request(chat_id=CHANNEL_ID, user_id=user_id)
            
            # --- NEW SUPPORT BUTTON CODE ---
            support_text = (
                "✅ **Registration Successful!**\n\n"
                "You have been approved to join the channel.\n\n"
                "This is our customer support executive. Contact them for further help."
            )
            
            # Button linking to the customer support ID
            support_keyboard = InlineKeyboardMarkup(
                [[InlineKeyboardButton("💬 Contact Customer Care", url="https://t.me/novapacsr")]]
            )
            
            await message.reply_text(
                text=support_text, 
                reply_markup=support_keyboard,
                disable_web_page_preview=True # Keeps the message clean
            )
            # -------------------------------
            
            logger.info(f"Approved join request for user {user_id}")
        except Exception as e:
            await message.reply_text("❌ Sorry, there was an error approving your request. Please try again later.")
            logger.error(f"Failed to approve {user_id}: {e}")
    else:
        await message.reply_text("Hi! Please use the register button sent to you when you requested to join the channel.")

if __name__ == "__main__":
    app.run()
