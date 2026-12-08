import os
import re
import threading
from flask import Flask
import telebot
from telebot import types

TOKEN = '9214135047:AAHHL9sHS2-sn-ihW5rYbfXLnOpLmta6ubE'
ADMIN_ID = 8052159825

LINKS = {
    '88000': 'https://' + 't.me/+wals0GaOKXYwOWE6',
    '150000': 'https://' + 't.me/+8gugozyfUjI0NDBi',
    '300000': 'https://' + 't.me/+tJxGTd1FjKUxMzcy'
}

WEBAPP_URL = 'https://' + 'azizamost265-dotcom.github.io/Azi_vip/?v=6'

bot = telebot.TeleBot(TOKEN)
user_data = {}
app = Flask(__name__)

@app.route('/')
def home():
    return "Aziza VIP Bot 24/7 ishlamoqda!"

@bot.message_handler(commands=['start'])
def start(message):
    args = message.text.split()
    if len(args) > 1 and args[1] == 'ad':
        start_ad(message.chat.id, message.from_user)
    else:
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("👑 VIP Kanallarga kirish", web_app=types.WebAppInfo(WEBAPP_URL)))
        bot.send_message(message.chat.id, "Assalomu alaykum! Quyidagi tugma orqali VIP bo'limga kiring:", reply_markup=markup)

def start_ad(chat_id, user):
    user_data[chat_id] = {
        'step': 1,
        'user': f"{user.first_name} (@{user.username})" if user.username else user.first_name,
        'id': user.id
    }
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("📢 Telegram kanalda", callback_data="ad_tg"),
        types.InlineKeyboardButton("📸 Instagram'da", callback_data="ad_ig"),
        types.InlineKeyboardButton("🔁 Ikkalasida", callback_data="ad_both"),
        types.InlineKeyboardButton("✍️ Boshqa joyda", callback_data="ad_other"),
        types.InlineKeyboardButton("Bekor qilish", callback_data="ad_cancel")
    )
    text = (
        "📣 *Reklama berish*\n\n"
        "Qanday reklama ekanini batafsil, narxi bilan yozing — ko'rib chiqib, o'zim bog'lanaman.\n\n"
        "*1/5. Reklama qayerda chiqishi kerak?*"
    )
    bot.send_message(chat_id, text, parse_mode="Markdown", reply_markup=markup)
@bot.callback_query_handler(func=lambda call: call.data.startswith(('ok_', 'no_')))
def handle_payment_decision(call):
    parts = call.data.split('_')
    action = parts[0]
    
    
    
        if not parts[1].isdigit() or int(parts[1]) == 0:
        bot.answer_callback_query(call.id, "Bu eski chekda mijoz ID aniqlanmagan! Yangi chekni bot ichidagi tugmadan kirib yuboring.", show_alert=True)
        return
    uid = int(parts[1])

       

    if action == 'ok':
        plan = parts[2]
        if plan == '400000':
            msg = "✅ *To'lovingiz tasdiqlandi!*\n\nShaxsiy uchrashuv vaqti va joyini kelishish uchun saytdagi shaxsiy chatga yozing 😊💋"
        else:
            link = LINKS.get(plan, LINKS['88000'])
            msg = f"✅ *To'lovingiz tasdiqlandi!*\n\nQuyidagi maxsus havola orqali yopiq kanalga qo'shilishingiz mumkin:\n👉 {link}"
        try:
            bot.send_message(uid, msg, parse_mode="Markdown")
            bot.edit_message_caption(call.message.caption + "\n\n✅ *TASDIQLANDI VA HAVOLA YUBORILDI!*", call.message.chat.id, call.message.message_id, parse_mode="Markdown")
        except Exception as e:
            bot.answer_callback_query(call.id, f"Xatolik: {e}", show_alert=True)
    else:
        try:
            bot.send_message(uid, "❌ *To'lov chekingiz rad etildi.*\n\nIltimos, to'lovni qayta tekshirib, haqiqiy chekni yuboring.")
            bot.edit_message_caption(call.message.caption + "\n\n❌ *RAD ETILDI!*", call.message.chat.id, call.message.message_id, parse_mode="Markdown")
        except Exception as e:
            bot.answer_callback_query(call.id, f"Xatolik: {e}", show_alert=True)

@bot.callback_query_handler(func=lambda call: call.data.startswith('ad_'))
def callback_ad(call):
    chat_id = call.message.chat.id
    if call.data == "ad_cancel":
        user_data.pop(chat_id, None)
        bot.edit_message_text("❌ Reklama so'rovi bekor qilindi.", chat_id, call.message.message_id)
        return

    places = {"ad_tg": "📢 Telegram kanalda", "ad_ig": "📸 Instagram'da", "ad_both": "🔁 Ikkalasida", "ad_other": "✍️ Boshqa joyda"}
    chosen = places.get(call.data, "")
    if chat_id not in user_data:
        user_data[chat_id] = {}
    user_data[chat_id]['place'] = chosen
    user_data[chat_id]['step'] = 2

    bot.edit_message_text(f"✔ {chosen}", chat_id, call.message.message_id)
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("Bekor qilish", callback_data="ad_cancel"))
    bot.send_message(chat_id, "*2/5. Reklama nima haqida?* Mahsulot yoki xizmatni, havolasini batafsil yozing.\n\nRasm yoki video bo'lsa, shu yerga yuboring:", parse_mode="Markdown", reply_markup=markup)

@bot.message_handler(func=lambda m: m.chat.id == ADMIN_ID and m.reply_to_message is not None)
def admin_reply(message):
    orig = message.reply_to_message.text or message.reply_to_message.caption or ""
    match = re.search(r'\((\d+)\)|ID:\s*(\d+)', orig)
    if match:
        uid = int(match.group(1) or match.group(2))
        try:
            bot.send_message(uid, f"💌 *Aziza vip 🇰🇿 javobi:*\n\n{message.text}", parse_mode="Markdown")
            bot.reply_to(message, "✅ Xabar mijozga yuborildi!")
        except Exception as e:
            bot.reply_to(message, f"❌ Yuborilmadi: {e}")

@bot.message_handler(content_types=['text', 'photo', 'video'])
def handle_steps(message):
    chat_id = message.chat.id
    if chat_id not in user_data or 'step' not in user_data[chat_id]:
        return

    step = user_data[chat_id]['step']
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("Bekor qilish", callback_data="ad_cancel"))

    if step == 2:
        user_data[chat_id]['about'] = message.text or message.caption or "Media fayl yuborildi"
        user_data[chat_id]['media'] = message
        user_data[chat_id]['step'] = 3
        bot.send_message(chat_id, "*3/5. Reklama byudjetingiz qancha?* (Qancha pul ajratmoqchisiz?):", parse_mode="Markdown", reply_markup=markup)
    elif step == 3:
        user_data[chat_id]['budget'] = message.text
        user_data[chat_id]['step'] = 4
        bot.send_message(chat_id, "*4/5. Reklama qachon va necha kunga chiqishi kerak?*:", parse_mode="Markdown", reply_markup=markup)
    elif step == 4:
        user_data[chat_id]['time'] = message.text
        user_data[chat_id]['step'] = 5
        bot.send_message(chat_id, "*5/5. Bog'lanish uchun Telegram username yoki telefon raqamingizni yozing:*", parse_mode="Markdown", reply_markup=markup)
    elif step == 5:
        user_data[chat_id]['contact'] = message.text
        d = user_data.pop(chat_id)
        admin_text = (
            f"📣 *YANGI REKLAMA BUYURTMASI!*\n\n"
            f"👤 Mijoz: {d.get('user')} (`{d.get('id')}`)\n"
            f"📍 Joyi: {d.get('place')}\n"
            f"📝 Haqida: {d.get('about')}\n"
            f"💰 Byudjet: {d.get('budget')}\n"
            f"⏳ Muddat: {d.get('time')}\n"
            f"📞 Aloqa: {d.get('contact')}"
        )
        bot.send_message(ADMIN_ID, admin_text, parse_mode="Markdown")
        if 'media' in d and d['media'].content_type in ['photo', 'video']:
            bot.forward_message(ADMIN_ID, chat_id, d['media'].message_id)
        bot.send_message(chat_id, "✅ *Arizangiz qabul qilindi!* Tez orada admin ko'rib chiqib, o'zi bog'lanadi.", parse_mode="Markdown")

def run_bot():
    bot.infinity_polling()

if __name__ == '__main__':
    threading.Thread(target=run_bot).start()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
