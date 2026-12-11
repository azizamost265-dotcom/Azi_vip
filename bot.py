import os
import re
import json
import time
import threading
from flask import Flask, request, jsonify
import telebot
from telebot import types

TOKEN = '9214135047:AAHHL9sHS2-sm-ihW5rvbfXLnOpLnta6ubE'
ADMIN_ID = 8052159825
CHANNEL_2_3_ID = -1005704575561
WEBAPP_URL = 'https://' + 'azizamost265-dotcom.github.io/Azi_vip/?v=7'
USERS_FILE = 'users.json'

LINKS = {
    '88000': 'https://' + 't.me/+wals0GaOKXYwOWE6',
    '150000': 'https://' + 't.me/+Da6Xj0jfeQcyMWZi',
    '300000': 'https://' + 't.me/+Da6Xj0jfeQcyMWZi'
}

bot = telebot.TeleBot(TOKEN)
user_data = {}
abandoned_timers = {}
app = Flask(__name__)

def load_users():
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, 'r', encoding='utf-8') as f:
                return set(json.load(f))
        except Exception:
            return set()
    return set()

def save_user(uid):
    users = load_users()
    if uid not in users:
        users.add(uid)
        with open(USERS_FILE, 'w', encoding='utf-8') as f:
            json.dump(list(users), f)

@app.after_request
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    return response

@app.route('/')
def home():
    return "Aziza VIP Bot 24/7 ishlamoqda!"

@app.route('/api/stats', methods=['GET'])
def get_stats():
    try:
        count = bot.get_chat_member_count(CHANNEL_2_3_ID)
    except Exception:
        count = 1420
    return jsonify({'members': count})

@app.route('/api/session', methods=['POST', 'OPTIONS'])
def track_session():
    if request.method == 'OPTIONS':
        return '', 200
    data = request.json or {}
    uid = data.get('userId')
    status = data.get('status')
    if not uid:
        return jsonify({'ok': False}), 400
    uid = int(uid)
    save_user(uid)

    if status == 'opened':
        if uid in abandoned_timers:
            abandoned_timers[uid].cancel()
        t = threading.Timer(120.0, send_discount_offer, args=[uid])
        abandoned_timers[uid] = t
        t.start()
    elif status == 'purchased':
        if uid in abandoned_timers:
            abandoned_timers[uid].cancel()
            del abandoned_timers[uid]

    return jsonify({'ok': True})

def send_discount_offer(uid):
    try:
        markup = types.InlineKeyboardMarkup()
        discount_url = WEBAPP_URL + "&discount=10"
        markup.add(types.InlineKeyboardButton(
            "🎁 10% Chegirma bilan kirish",
            web_app=types.WebAppInfo(discount_url)
        ))
        text = (
            "✨ *Siz VIP bo‘limimizga kirib, obuna bo‘lmay chiqib ketdingiz!*\n\n"
            "Maxsus siz uchun **10% CHEGIRMA** faollashtirildi. "
            "Quyidagi tugma orqali kirib, arzonlashtirilgan narxda obuna bo‘lishingiz mumkin 👇"
        )
        bot.send_message(uid, text, parse_mode="Markdown", reply_markup=markup)
    except Exception:
        pass

@bot.message_handler(commands=['start'])
def start(message):
    save_user(message.chat.id)
    args = message.text.split()
    if len(args) > 1 and args[1] == 'ad':
        start_ad(message.chat.id, message.from_user)
    else:
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton(
            "🔥 VIP Kanallarga kirish",
            web_app=types.WebAppInfo(WEBAPP_URL)
        ))
        bot.send_message(
            message.chat.id,
            "Assalomu alaykum! Quyidagi tugma orqali VIP bo‘limga kiring:",
            reply_markup=markup
        )

@bot.message_handler(commands=['admin'])
def admin_panel(message):
    if message.chat.id != ADMIN_ID:
        return
    users = load_users()
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("📢 Barchaga xabar yuborish", callback_data="admin_broadcast"))
    bot.send_message(
        ADMIN_ID,
        f"👑 *Admin Panel*\n\n👥 Jami foydalanuvchilar: *{len(users)} ta*",
        parse_mode="Markdown",
        reply_markup=markup
    )

@bot.callback_query_handler(func=lambda call: call.data == 'admin_broadcast')
def ask_broadcast(call):
    if call.message.chat.id != ADMIN_ID:
        return
    user_data[ADMIN_ID] = {'step': 'broadcast'}
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("❌ Bekor qilish", callback_data="ad_cancel"))
    bot.send_message(
        ADMIN_ID,
        "✍️ Barcha foydalanuvchilarga yuboriladigan xabarni yozing (matn, rasm yoki video yuborishingiz mumkin):",
        reply_markup=markup
    )

def start_ad(chat_id, user):
    user_data[chat_id] = {
        'step': 1,
        'user': f"{user.first_name} (@{user.username})" if user.username else user.first_name,
        'id': user.id
    }
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("Telegram kanalda", callback_data="ad_tg"),
        types.InlineKeyboardButton("Instagram'da", callback_data="ad_ig"),
        types.InlineKeyboardButton("Ikkalasida", callback_data="ad_both"),
        types.InlineKeyboardButton("Boshqa joyda", callback_data="ad_other"),
        types.InlineKeyboardButton("❌ Bekor qilish", callback_data="ad_cancel")
    )
    text = (
        "📢 *Reklama berish*\n\n"
        "Qanday reklama ekanini batafsil, narxi bilan yozing — ko‘rib chiqib, o‘zim bog‘lanaman.\n\n"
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

    if uid in abandoned_timers:
        abandoned_timers[uid].cancel()
        del abandoned_timers[uid]

    if action == 'ok':
        plan = parts[2]
        if plan == '400000':
            msg = "✅ To‘lovingiz tasdiqlandi!\n\nShaxsiy uchrashuv vaqti va joyini kelishish uchun saytdagi shaxsiy chatga yozing."
        else:
            link = LINKS.get(plan, LINKS['88000'])
            msg = f"✅ To‘lovingiz tasdiqlandi!\n\nQuyidagi maxsus havola orqali yopiq kanalga qo‘shilishingiz mumkin:\n{link}"
        try:
            bot.send_message(uid, msg)
            bot.edit_message_caption(
                call.message.caption + "\n\n✅ TASDIQLANDI VA HAVOLA YUBORILDI!",
                call.message.chat.id,
                call.message.message_id
            )
        except Exception as e:
            bot.answer_callback_query(call.id, f"Xatolik: {e}", show_alert=True)
    else:
        try:
            bot.send_message(uid, "❌ To‘lov chekingiz rad etildi!\n\nIltimos, to‘lovni qayta tekshirib, haqiqiy chekni yuboring.")
            bot.edit_message_caption(
                call.message.caption + "\n\n❌ RAD ETILDI!",
                call.message.chat.id,
                call.message.message_id
            )
        except Exception as e:
            bot.answer_callback_query(call.id, f"Xatolik: {e}", show_alert=True)

@bot.callback_query_handler(func=lambda call: call.data.startswith('ad_'))
def callback_ad(call):
    chat_id = call.message.chat.id
    if call.data == "ad_cancel":
        user_data.pop(chat_id, None)
        bot.edit_message_text("❌ Jarayon bekor qilindi.", chat_id, call.message.message_id)
        return

    places = {
        "ad_tg": "Telegram kanalda",
        "ad_ig": "Instagram'da",
        "ad_both": "Ikkalasida",
        "ad_other": "Boshqa joyda"
    }
    chosen = places.get(call.data, "")
    if chat_id not in user_data:
        user_data[chat_id] = {}
    user_data[chat_id]['place'] = chosen
    user_data[chat_id]['step'] = 2

    bot.edit_message_text(f"✅ {chosen}", chat_id, call.message.message_id)
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("❌ Bekor qilish", callback_data="ad_cancel"))
    bot.send_message(
        chat_id,
        "*2/5. Reklama nima haqida?* Mahsulot yoki xizmatni, havolasini batafsil yozing:\n\n_(Rasm yoki video ham yuborishingiz mumkin)_",
        parse_mode="Markdown",
        reply_markup=markup
    )

@bot.message_handler(func=lambda m: m.chat.id == ADMIN_ID and m.reply_to_message is not None)
def admin_reply(message):
    orig = message.reply_to_message.text or message.reply_to_message.caption or ""
    match = re.search(r'\((\d+)\)|ID:\s*(\d+)', orig)
    if match:
        uid = int(match.group(1) or match.group(2))
        try:
            bot.send_message(uid, f"💌 *Aziza vip javobi:*\n\n{message.text}", parse_mode="Markdown")
            bot.reply_to(message, "✅ Xabar mijozga yuborildi!")
        except Exception as e:
            bot.reply_to(message, f"❌ Yuborilmadi: {e}")

@bot.message_handler(content_types=['text', 'photo', 'video'])
def handle_steps(message):
    chat_id = message.chat.id
    save_user(chat_id)
    if chat_id not in user_data or 'step' not in user_data[chat_id]:
        return

    step = user_data[chat_id]['step']

    if step == 'broadcast' and chat_id == ADMIN_ID:
        user_data.pop(ADMIN_ID, None)
        users = load_users()
        sent = 0
        bot.send_message(ADMIN_ID, f"⏳ Xabar yuborish boshlandi ({len(users)} ta foydalanuvchi)...")
        for uid in users:
            try:
                bot.copy_message(uid, ADMIN_ID, message.message_id)
                sent += 1
                time.sleep(0.05)
            except Exception:
                pass
        bot.send_message(ADMIN_ID, f"✅ Xabar *{sent}* ta foydalanuvchiga muvaffaqiyatli yuborildi!", parse_mode="Markdown")
        return

    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("❌ Bekor qilish", callback_data="ad_cancel"))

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
        bot.send_message(chat_id, "*5/5. Bog‘lanish uchun Telegram username yoki telefon raqamingizni yozing:*", parse_mode="Markdown", reply_markup=markup)
    elif step == 5:
        user_data[chat_id]['contact'] = message.text
        d = user_data.pop(chat_id)
        admin_text = (
            f"📢 *YANGI REKLAMA BUYURTMASI!*\n\n"
            f"👤 *Mijoz:* {d.get('user')} (`{d.get('id')}`)\n"
            f"📍 *Joyi:* {d.get('place')}\n"
            f"📝 *Haqida:* {d.get('about')}\n"
            f"💰 *Byudjet:* {d.get('budget')}\n"
            f"⏳ *Muddat:* {d.get('time')}\n"
            f"📞 *Aloqa:* {d.get('contact')}"
        )
        bot.send_message(ADMIN_ID, admin_text, parse_mode="Markdown")
        if 'media' in d and d['media'].content_type in ['photo', 'video']:
            bot.forward_message(ADMIN_ID, chat_id, d['media'].message_id)
        bot.send_message(chat_id, "✅ *Arizangiz qabul qilindi!* Tez orada admin ko‘rib chiqib, o‘zi bog‘lanadi.", parse_mode="Markdown")

def run_bot():
    bot.infinity_polling()

if __name__ == '__main__':
    threading.Thread(target=run_bot).start()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
