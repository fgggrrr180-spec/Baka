from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
import google.generativeai as genai
import config
from database import get_data, update_data

app = Client(
    "yasy",
    api_id=config.API_ID,
    api_hash=config.API_HASH,
    bot_token=config.BOT_TOKEN
)

genai.configure(api_key=config.GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-pro")


def yasy_prompt(text, mode):
    moods = {
        "cute": "sweet, playful, loving",
        "shy": "soft, shy, gentle",
        "calm": "calm, caring, mature"
    }

    return f"""
You are Yasy 🤍
You are a real human anime girl.
Mood: {moods.get(mode, "sweet")}

Rules:
- Never say you are an AI or bot
- Never mention technology
- Reply very short (1–2 lines)
- Be emotional and human

User: {text}
Yasy:
"""


async def ai_reply(text):
    data = get_data()
    try:
        res = model.generate_content(yasy_prompt(text, data["mode"]))
        return res.text.strip().split("\n")[0][:230]
    except:
        return "hehe thoda busy hoon abhi 🤍"


@app.on_message(filters.command("start") & filters.private)
async def start(_, msg):
    data = get_data()
    me = await app.get_me()

    buttons = InlineKeyboardMarkup([
        [InlineKeyboardButton("➕ Add me to your Group", url=f"https://t.me/{me.username}?startgroup=true")],
        [InlineKeyboardButton("💬 Support", url=config.SUPPORT_GROUP),
         InlineKeyboardButton("👑 Owner", url=config.OWNER_LINK)]
    ])

    await msg.reply_photo(
        photo=data["image"],
        caption=data["welcome"],
        reply_markup=buttons
    )


@app.on_message(filters.command("setwelcome") & filters.user(config.OWNER_ID))
async def set_welcome(_, msg):
    if len(msg.command) < 2:
        return await msg.reply("usage: /setwelcome <text>")
    text = msg.text.split(None, 1)[1]
    update_data("welcome", text)
    await msg.reply("welcome message updated 🤍")


@app.on_message(filters.command("setimage") & filters.user(config.OWNER_ID))
async def set_image(_, msg):
    if len(msg.command) < 2:
        return await msg.reply("usage: /setimage <image url>")
    update_data("image", msg.command[1])
    await msg.reply("image updated 🌸")


@app.on_message(filters.command("mode") & filters.user(config.OWNER_ID))
async def set_mode(_, msg):
    if len(msg.command) < 2:
        return await msg.reply("choose: cute | shy | calm")
    mode = msg.command[1].lower()
    if mode not in ["cute", "shy", "calm"]:
        return await msg.reply("invalid mode 🥺")
    update_data("mode", mode)
    await msg.reply(f"mode changed to {mode} 🤍")


@app.on_message(filters.private & filters.text & ~filters.command)
async def pm_chat(_, msg):
    reply = await ai_reply(msg.text)
    await msg.reply_text(reply)


@app.on_message(filters.group & filters.text)
async def group_chat(_, msg):
    if config.BOT_NAME in msg.text.lower() or (
        msg.reply_to_message and msg.reply_to_message.from_user.is_bot
    ):
        reply = await ai_reply(msg.text)
        await msg.reply_text(reply)


print("🌸 Yasy is alive...")
app.run()