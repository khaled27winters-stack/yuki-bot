import telebot
import random
import time
from threading import Thread

TOKEN = 8640881962:AAE3MHdj1qfrG_BElqEyilWkPGx1AB_qmMc
bot = telebot.TeleBot(TOKEN)

# ===== GAME STATE =====
game_active = False
players = {}
joined_players = []
current_answer = ""
max_players = 20
min_players = 4

waiting_lobby = False

# ===== WORDS =====
words = [
"سيارة","مدرسة","كتاب","هاتف","كرسي","نافذة","باب","شمس","قمر","شارع",
"حديقة","مستشفى","جامعة","مطعم","ملعب","مكتب","قلم","دفتر","حاسوب","ساعة",
"مدينة","قرية","نهر","جبل","بحر","طريق","جسر","طائرة","قطار","سفينة",
"غرفة","مطبخ","حمام","سرير","وسادة","بطانية","مصباح","كاميرا","هاتف","راديو",
"مطر","ثلج","رياح","حر","برد","صيف","شتاء","خريف","ربيع","شجرة"
]
    
    
]

emoji_map = {
    "🍍": "اناناس",
    "🍎": "تفاحة",
    "🚗": "سيارة",
    "🔥": "نار",
    "😂": "ضحك",
    "⚽": "كرة"
    "💎": "الماس"
    "🍿": "فشار"
    "🦢": "بطة"
    "🍰": "كيك"
    "🔥": "نار"
}

emojis = list(emoji_map.keys())

# ===== UTIL =====
def reset_game():
    global game_active, players, joined_players, current_answer, waiting_lobby
    game_active = False
    players = {}
    joined_players = []
    current_answer = ""
    waiting_lobby = False

def add_point(user):
    players[user] = players.get(user, 0) + 1
    bot.send_message(user_id, f"@{user} احرز نقطة 🎯")

# ===== LOBBY SYSTEM =====
def lobby_timer(chat_id):
    global waiting_lobby, game_active

    time.sleep(60)

    if len(joined_players) < min_players:
        bot.send_message(chat_id, "❌ ماكو لاعبين كافي، تم إلغاء اللعبة")
        reset_game()
        return

    bot.send_message(chat_id, "🎮 اللعبة بدأت! حظ موفق 🔥")
    game_active = True
    start_game(chat_id)

# ===== GAME LOOP =====
def start_game(chat_id):
    global current_answer, game_active

    while game_active:
        bot.send_message(chat_id, "🔥 حدث...")

        time.sleep(3)

        game_type = random.choice(["emoji", "number", "word"])

        # ===== EMOJI =====
        if game_type == "emoji":
            emoji = random.choice(emojis)
            current_answer = emoji_map[emoji]
            bot.send_message(chat_id, emoji)

        # ===== NUMBER =====
        elif game_type == "number":
            num = str(random.randint(100, 999))
            current_answer = num
            bot.send_message(chat_id, num)

        # ===== WORD =====
        else:
            word = random.choice(words)
            current_answer = word
            bot.send_message(chat_id, word)

        time.sleep(6)

# ===== CHECK ANSWER =====
def check_answer(message):
    global game_active

    if not game_active:
        return

    user = message.from_user.username
    text = message.text.strip()

    if user is None:
        return

    if text == current_answer:
        players[user] = players.get(user, 0) + 1

        bot.send_message(message.chat.id,
            f"🎯 @{user} احزر نقطة")

        if players[user] >= 10:
            bot.send_message(message.chat.id,
                f"🏆 مبروك @{user}، سحلت ابو الكروب، يلا احكم 🙄")
            reset_game()

# ===== COMMAND: JOIN GAME =====
@bot.message_handler(commands=['play'])
def play(message):
    global waiting_lobby

    chat_id = message.chat.id
    user = message.from_user.username

    if user is None:
        return

    if user not in joined_players:
        if len(joined_players) >= max_players:
            bot.reply_to(message, "❌ اللعبة ممتلئة")
            return

        joined_players.append(user)
        bot.reply_to(message, f"✔ @{user} انضم للعبة")

    if not waiting_lobby:
        waiting_lobby = True
        bot.send_message(chat_id,
            "🎮 تم بدء التسجيل...\nارسل /play للانضمام\n⏳ لديك دقيقة")
        Thread(target=lobby_timer, args=(chat_id,)).start()

# ===== START GAME MANUALLY =====
@bot.message_handler(commands=['startgame'])
def startgame(message):
    chat_id = message.chat.id
    Thread(target=start_game, args=(chat_id,)).start()

# ===== BOT CALL =====
@bot.message_handler(func=lambda m: True)
def all_messages(message):
    text = message.text.lower()

    # 👀 YUKI CALL
    if "يوكي" in text:
        bot.reply_to(message, "🫦 ها يا عين يوكي انت")

    # GAME CHECK
    check_answer(message)

bot.infinity_polling()