import os
from telegram import Update, ParseMode
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, CallbackContext
from dotenv import load_dotenv
from players import load_players, find_player

load_dotenv()
# Read from environment variables. Do NOT put the raw token or full URLs here.
# If you accidentally committed or pasted your token into code, regenerate it via @BotFather.
TOKEN = os.getenv("TELEGRAM_TOKEN")
CHANNEL_1 = os.getenv("CHANNEL_1")  # e.g. @yourchannel1 or username without @
CHANNEL_2 = os.getenv("CHANNEL_2")  # e.g. @yourchannel2 or username without @

if not TOKEN:
    print("Warning: TELEGRAM_TOKEN not set. Set environment variable or create a .env file.")

players = load_players()


def start(update: Update, context: CallbackContext):
    text = (
        "Assalomu alaykum! Liverpool botga xush kelibsiz.\n"
        "O'yinchi ismini yozing (masalan: Salah) va men uning haqida ma'lumot va rasmni yuboraman.\n"
        "Buyruqlar: /help\n"
        "Eslatma: botdan foydalanishdan oldin sizdan ikkita kanalga obuna bo'lish so'raladi.\n"
        "Agar admin sizga kanallarni sozlamagan bo'lsa, bot ishlamaydi — admin `.env` faylida CHANNEL_1 va CHANNEL_2 ni to'ldirsin."
    )
    update.message.reply_text(text)


def _channel_link(ch: str) -> str:
    if not ch:
        return None
    ch_clean = ch.lstrip("@")
    return f"https://t.me/{ch_clean}"


def _check_subscriptions(user_id: int, bot) -> list:
    """Return list of channels the user is NOT a member of. If channels not configured, return empty list.

    This expects CHANNEL_1/CHANNEL_2 to be public usernames (with or without @).
    """
    missing = []
    channels = [CHANNEL_1, CHANNEL_2]
    if not any(channels):
        # No channel enforcement configured
        return []

    for ch in channels:
        if not ch:
            # treat as missing so admin can see message
            missing.append(ch)
            continue
        ch_id = ch if ch.startswith("@") else f"@{ch}"
        try:
            member = bot.get_chat_member(ch_id, user_id)
            if member.status not in ("member", "creator", "administrator"):
                missing.append(ch_id)
        except Exception:
            # Could be that bot isn't member/admin of the channel or channel is private
            missing.append(ch_id)

    return missing


def help_cmd(update: Update, context: CallbackContext):
    text = (
        "/start — botni boshlash\n"
        "/help — yordam\n"
        "Yoki shunchaki o'yinchi nomini yozing, masalan: Mohamed Salah\n"
    )
    update.message.reply_text(text)


def player_lookup_handler(update: Update, context: CallbackContext):
    text = update.message.text.strip()
    if not text:
        update.message.reply_text("Iltimos, o'yinchining ismini yozing.")
        return

    # enforce channel subscription
    user_id = update.effective_user.id
    missing = _check_subscriptions(user_id, context.bot)
    if missing:
        links = []
        for ch in missing:
            if not ch:
                continue
            ch_link = _channel_link(ch)
            if ch_link:
                links.append(f"{ch}: {ch_link}")
            else:
                links.append(ch)

        msg = "Botdan foydalanish uchun iltimos quyidagi kanallarga obuna bo'ling:\n"
        msg += "\n".join(links)
        msg += "\n\nObuna bo'lgach /checksubs buyrug'ini yuboring yoki yana bir bor ism yozib ko'ring."
        update.message.reply_text(msg)
        return

    p = find_player(text, players)
    if not p:
        # try to provide suggestions using difflib
        from difflib import get_close_matches
        names = [x.get("name") for x in players]
        suggestions = get_close_matches(text, names, n=3, cutoff=0.5)
        if suggestions:
            update.message.reply_text("Topilmadi. Balki mana bular bo'lishi mumkin:\n" + "\n".join(suggestions))
        else:
            update.message.reply_text("Kechirasiz, o'yinchi topilmadi.")
        return

    caption = (
        f"*{p.get('name')}*\n"
        f"Vazifa: {p.get('position')}\n"
        f"Liverpool uchun gollar: {p.get('goals_for_liverpool')}\n\n"
        f"{p.get('bio')}"
    )

    # send photo with caption
    img = p.get("image")
    try:
        update.message.reply_photo(photo=img, caption=caption, parse_mode=ParseMode.MARKDOWN)
    except Exception as e:
        # fallback: send text only
        update.message.reply_text(caption, parse_mode=ParseMode.MARKDOWN)


def checksubs_cmd(update: Update, context: CallbackContext):
    user_id = update.effective_user.id
    missing = _check_subscriptions(user_id, context.bot)
    if not any([CHANNEL_1, CHANNEL_2]):
        update.message.reply_text("Kanal sozlanmagan: admin .env faylida CHANNEL_1 va CHANNEL_2 ni belgilang.")
        return

    if not missing:
        update.message.reply_text("Siz barcha kerakli kanallarga obuna bo'lgansiz. Endi o'yinchi nomini yuboring.")
        return

    links = []
    for ch in missing:
        if not ch:
            continue
        ch_link = _channel_link(ch)
        if ch_link:
            links.append(f"{ch}: {ch_link}")
        else:
            links.append(ch)

    msg = "Siz hali quyidagi kanallarga obuna bo'lmagansiz:\n" + "\n".join(links)
    msg += "\n\nIltimos obuna bo'lgach qayta /checksubs yuboring."
    update.message.reply_text(msg)


def main():
    if not TOKEN:
        print("Bot token missing. Exiting.")
        return

    updater = Updater(TOKEN, use_context=True)
    dp = updater.dispatcher

    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("help", help_cmd))
    dp.add_handler(MessageHandler(Filters.text & ~Filters.command, player_lookup_handler))

    print("Starting bot...")
    updater.start_polling()
    updater.idle()


if __name__ == "__main__":
    main()
