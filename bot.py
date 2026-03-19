"""
Telegram Token Purchase Bot
============================
Setup:
  pip install python-telegram-bot
  BOT_TOKEN aapka BotFather wala token yahan daalein

Run:
  python bot.py
"""

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

# ─────────────────────────────────────────────
#  CONFIG — sirf yahan badlein
# ─────────────────────────────────────────────
BOT_TOKEN = "8508265439:AAGvjQx2FLlw_PKhJrV71GeXN0NmgIExUPI"   # BotFather se mila token
PRICE_PER_TOKEN = 199                          # ₹ per base token

# Package format: (base_tokens, bonus_tokens)
PACKAGES = [
    (5,   0),
    (10,  2),
    (15,  3),
    (25,  5),
    (40,  8),
    (60, 12),
    (80, 16),
]

# Payment UPI / instructions (optional — yahan apna UPI ID daalein)
UPI_ID = "softserv@ybl"   # ya "" agar abhi nahi chahiye

# Admin ka Telegram user ID (orders dekhne ke liye)
ADMIN_ID = 6941534778   # apna Telegram user ID daalein
# ─────────────────────────────────────────────


def build_package_label(base: int, bonus: int) -> str:
    """Button ka label banata hai."""
    price = base * PRICE_PER_TOKEN
    if bonus:
        return f"{base}+{bonus} Tokens - ₹{price:,}"
    return f"{base} Tokens - ₹{price:,}"


def build_keyboard() -> InlineKeyboardMarkup:
    """2-column inline keyboard banata hai."""
    buttons = []
    row = []
    for i, (base, bonus) in enumerate(PACKAGES):
        label = build_package_label(base, bonus)
        callback = f"buy:{base}:{bonus}"
        row.append(InlineKeyboardButton(label, callback_data=callback))
        if len(row) == 2:          # 2 buttons per row
            buttons.append(row)
            row = []
    if row:                        # aakhiri odd button
        buttons.append(row)
    return InlineKeyboardMarkup(buttons)


# ─── /start handler ───────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    first_name = user.first_name or "User"

    welcome_text = (
        f"😊 *Welcome {first_name} Ji*\n\n"
        f"How many Tokens do you want?\n"
        f"💰 *Price per token: ₹{PRICE_PER_TOKEN}*"
    )

    await update.message.reply_text(
        welcome_text,
        parse_mode="Markdown",
        reply_markup=build_keyboard(),
    )


# ─── Button click handler ─────────────────────
async def handle_purchase(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    _, base_str, bonus_str = query.data.split(":")
    base = int(base_str)
    bonus = int(bonus_str)
    total_tokens = base + bonus
    price = base * PRICE_PER_TOKEN
    user = query.from_user

    # User ko confirmation message
    msg = (
        f"✅ *Order Summary*\n\n"
        f"👤 Name: {user.first_name}\n"
        f"🎟️ Tokens: {base}"
        + (f" + {bonus} (bonus)" if bonus else "")
        + f" = *{total_tokens} Tokens*\n"
        f"💵 Amount: *₹{price:,}*\n\n"
    )

    if UPI_ID:
        msg += (
            f"💳 *Payment Details*\n"
            f"UPI ID: `{UPI_ID}`\n"
            f"Amount: ₹{price:,}\n\n"
            f"Payment karne ke baad screenshot bhejein. "
            f"Tokens 15 minutes mein activate ho jayenge. 🚀"
        )
    else:
        msg += "Admin se contact karein payment ke liye. 🚀"

    await query.edit_message_text(
        msg,
        parse_mode="Markdown",
    )

    # Admin ko notification
    if ADMIN_ID:
        admin_msg = (
            f"🛒 *New Token Order*\n\n"
            f"User: [{user.first_name}](tg://user?id={user.id})\n"
            f"User ID: `{user.id}`\n"
            f"Package: {base}+{bonus} Tokens\n"
            f"Amount: ₹{price:,}"
        )
        try:
            await context.bot.send_message(
                chat_id=ADMIN_ID,
                text=admin_msg,
                parse_mode="Markdown",
            )
        except Exception:
            pass  # Admin notify fail hone par bot rukta nahi


# ─── /menu handler (wapas menu dikhane ke liye) ─
async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        f"💰 *Price per token: ₹{PRICE_PER_TOKEN}*\n\nPackage select karein:",
        parse_mode="Markdown",
        reply_markup=build_keyboard(),
    )


# ─── Main ─────────────────────────────────────
def main() -> None:
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("menu", menu))
    app.add_handler(CallbackQueryHandler(handle_purchase, pattern=r"^buy:"))

    print("✅ Bot chal raha hai... (Ctrl+C se band karein)")
    app.run_polling()


if __name__ == "__main__":
    main()
