import telebot
import random
from datetime import datetime, timedelta

TOKEN = "8832824886:AAFTzYVJeG6XlvG1IVJTxWKDGgASgGWZzW4"
bot = telebot.TeleBot(TOKEN)

# BANCO DE DADOS SIMPLES PRA GUARDAR LEVEL E XP
usuarios = {}

frases_zoeira = [
    "Esse aqui daria um belo casal 😏", "Tá na cara que tem clima entre vocês",
    "Shipou oficial 💘", "Vocês dois combinam demais!", "Alguém tá afim aqui 👀"
]

piadas = [
    "O que o pato falou pro outro pato? Nada, ele é mudo kkk",
    "Por que o livro de matemática se suicidou? Tinha muitos problemas"
]

# FUNÇÃO PRA VERIFICAR SE É ADM
def is_admin(chat_id, user_id):
    try:
        member = bot.get_chat_member(chat_id, user_id)
        return member.status in ['administrator', 'creator']
    except:
        return False

# FUNÇÃO PRA PEGAR DADOS DO USUÁRIO
def get_user(user_id):
    if user_id not in usuarios:
        usuarios[user_id] = {"xp": 0, "level": 1, "msgs": 0}
    return usuarios[user_id]

def upar_level(user_id, nome):
    user = get_user(user_id)
    user["msgs"] += 1
    user["xp"] += 1
    
    # A CADA 40 MSGS SOBE 1 LEVEL
    if user["xp"] >= 40:
        if user["level"] < 100: # LEVEL MAXIMO 100
            user["xp"] = 0
            user["level"] += 1
            return f"🎉 PARABÉNS {nome}! 🎉\nVocê subiu para o **NÍVEL {user['level']}**!"
    return None

# === /START ===
@bot.message_handler(commands=['start'])
def start(mensagem):
    bot.reply_to(mensagem, f"""👋 Opa! Eu sou o SUPERBOT

Manda /menu pra ver tudo que eu faço
Manda mensagem no grupo pra upar de nível 😈""")

# === BOAS VINDAS ===
@bot.message_handler(content_types=['new_chat_members'])
def boas_vindas(mensagem):
    for new_user in mensagem.new_chat_members:
        nome = new_user.first_name
        texto = f"""👋 SEJA BEM-VINDO(A) {nome} !!! 👋

Bem-vindo ao grupo! 
Manda /menu pra ver todos os comandos do bot
Manda mensagem pra upar de nível 😈"""
        bot.send_message(mensagem.chat.id, texto)

# === MENU ===
@bot.message_handler(commands=['menu'])
def menu(mensagem):
    texto = """**SUPERBOT - MENU COMPLETO**

**GERAL** 
/start /menu /oi /hora /info /id /level

**DIVERSÃO**
/brincadeira /chipa /sorteio /piada /dado /moeda

**UTILIDADES** 
/calc /link

**ADMIN - SÓ ADM DO GRUPO**
/ban /kick /del /mute /unmute

Upa de nível a cada 40 mensagens! Max: Nível 100"""
    bot.reply_to(mensagem, texto)

@bot.message_handler(commands=['level'])
def ver_level(mensagem):
    user = get_user(mensagem.from_user.id)
    nome = mensagem.from_user.first_name
    faltam = 40 - user["xp"]
    bot.reply_to(mensagem, f"""**LEVEL DE {nome.upper()}**
    
Nível: {user['level']}/100
XP: {user['xp']}/40
Mensagens: {user['msgs']}

Faltam {faltam} msgs pra upar!""")

@bot.message_handler(commands=['oi'])
def oi(mensagem): 
    bot.reply_to(mensagem, "Oii! Tudo bem? 😄")

@bot.message_handler(commands=['hora'])
def hora(mensagem): 
    bot.reply_to(mensagem, f"Agora são {datetime.now().strftime('%H:%M:%S')}")

@bot.message_handler(commands=['info'])
def info(mensagem):
    u = mensagem.from_user
    bot.reply_to(mensagem, f"**Suas infos:**\nNome: {u.first_name}\nID: {u.id}")

@bot.message_handler(commands=['id'])
def id(mensagem): 
    bot.reply_to(mensagem, f"Seu ID: {mensagem.from_user.id}")

# === DIVERSÃO ===
@bot.message_handler(commands=['brincadeira'])
def brincadeira(mensagem): 
    bot.reply_to(mensagem, random.choice(frases_zoeira))

@bot.message_handler(commands=['chipa'])
def chipa(mensagem):
    if mensagem.chat.type in ['group', 'supergroup']:
        try:
            membros = bot.get_chat_administrators(mensagem.chat.id)
            p1 = random.choice(membros).user.first_name
            p2 = random.choice(membros).user.first_name
            while p1 == p2: 
                p2 = random.choice(membros).user.first_name
            bot.reply_to(mensagem, f"💘 SHIP OFICIAL 💘\n{p1} + {p2} = CASAL!")
        except: 
            bot.reply_to(mensagem, "Erro ao pegar membros")
    else: 
        bot.reply_to(mensagem, "Só funciona em grupo!")

@bot.message_handler(commands=['sorteio'])
def sorteio(mensagem): 
    bot.reply_to(mensagem, f"Sorteando... 🎲\nCaiu em: {mensagem.from_user.first_name}!")

@bot.message_handler(commands=['piada'])
def piada(mensagem): 
    bot.reply_to(mensagem, random.choice(piadas))

@bot.message_handler(commands=['dado'])
def dado(mensagem): 
    bot.reply_to(mensagem, f"Você tirou: {random.randint(1,6)} 🎲")

@bot.message_handler(commands=['moeda'])
def moeda(mensagem): 
    bot.reply_to(mensagem, f"Caiu: {random.choice(['Cara', 'Coroa'])} 🪙")

# === UTILIDADES ===
@bot.message_handler(commands=['calc'])
def calc(mensagem):
    try:
        conta = mensagem.text.replace('/calc ', '')
        resultado = eval(conta)
        bot.reply_to(mensagem, f"Resultado: {resultado}")
    except: 
        bot.reply_to(mensagem, "Use: /calc 2+2")

@bot.message_handler(commands=['link'])
def link(mensagem):
    if mensagem.chat.type in ['group', 'supergroup']:
        try:
            link_convite = bot.export_chat_invite_link(mensagem.chat.id)
            bot.reply_to(mensagem, f"🔗 Link do grupo:\n{link_convite}")
        except:
            bot.reply_to(mensagem, "❌ Não tenho permissão pra pegar o link. Me coloca como ADM")
    else:
        bot.reply_to(mensagem, "Esse comando só funciona em grupo!")

# === ADMIN - AGORA SÓ ADM PODE USAR ===
@bot.message_handler(commands=['ban'])
def ban(mensagem):
    if not is_admin(mensagem.chat.id, mensagem.from_user.id):
        return bot.reply_to(mensagem, "❌ Só administradores podem usar esse comando!")
    
    if mensagem.reply_to_message:
        try: 
            bot.ban_chat_member(mensagem.chat.id, mensagem.reply_to_message.from_user.id)
            bot.reply_to(mensagem, f"🔨 {mensagem.reply_to_message.from_user.first_name} foi banido!")
        except: 
            bot.reply_to(mensagem, "Sem permissão. Me coloca como ADM")
    else: 
        bot.reply_to(mensagem, "Responde a msg da pessoa")

@bot.message_handler(commands=['kick'])
def kick(mensagem):
    if not is_admin(mensagem.chat.id, mensagem.from_user.id):
        return bot.reply_to(mensagem, "❌ Só administradores podem usar esse comando!")
        
    if mensagem.reply_to_message:
        try: 
            bot.ban_chat_member(mensagem.chat.id, mensagem.reply_to_message.from_user.id)
            bot.unban_chat_member(mensagem.chat.id, mensagem.reply_to_message.from_user.id)
            bot.reply_to(mensagem, f"👢 {mensagem.reply_to_message.from_user.first_name} foi expulso!")
        except: 
            bot.reply_to(mensagem, "Sem permissão. Me coloca como ADM")
    else: 
        bot.reply_to(mensagem, "Responde a msg da pessoa")

@bot.message_handler(commands=['del'])
def delete(mensagem):
    if not is_admin(mensagem.chat.id, mensagem.from_user.id):
        return bot.reply_to(mensagem, "❌ Só administradores podem usar esse comando!")
        
    if mensagem.reply_to_message:
        try: 
            bot.delete_message(mensagem.chat.id, mensagem.reply_to_message.message_id)
            bot.delete_message(mensagem.chat.id, mensagem.message_id)
        except: 
            bot.reply_to(mensagem, "Sem permissão. Me coloca como ADM")

@bot.message_handler(commands=['mute'])
def mute(mensagem):
    if not is_admin(mensagem.chat.id, mensagem.from_user.id):
        return bot.reply_to(mensagem, "❌ Só administradores podem usar esse comando!")
    if mensagem.reply_to_message:
        try:
            until = datetime.now() + timedelta(hours=1)
            bot.restrict_chat_member(mensagem.chat.id, mensagem.reply_to_message.from_user.id, until_date=until)
            bot.reply_to(mensagem, f"🔇 {mensagem.reply_to_message.from_user.first_name} foi mutado por 1h")
        except:
            bot.reply_to(mensagem, "Sem permissão. Me coloca como ADM")
    else:
        bot.reply_to(mensagem, "Responde a msg da pessoa")

@bot.message_handler(commands=['unmute'])
def unmute(mensagem):
    if not is_admin(mensagem.chat.id, mensagem.from_user.id):
        return bot.reply_to(mensagem, "❌ Só administradores podem usar esse comando!")
    if mensagem.reply_to_message:
        try:
            bot.restrict_chat_member(mensagem.chat.id, mensagem.reply_to_message.from_user.id, can_send_messages=True)
            bot.reply_to(mensagem, f"🔊 {mensagem.reply_to_message.from_user.first_name} foi desmutado")
        except:
            bot.reply_to(mensagem, "Sem permissão. Me coloca como ADM")
    else:
        bot.reply_to(mensagem, "Responde a msg da pessoa")

# === DETECTOR DE MENSAGENS PRA UPAR LEVEL ===
@bot.message_handler(func=lambda msg: True)
def contador(mensagem):
    if mensagem.from_user and not mensagem.text.startswith('/'):
        user_id = mensagem.from_user.id
        nome = mensagem.from_user.first_name
        upou = upar_level(user_id, nome)
        if upou:
            bot.send_message(mensagem.chat.id, upou)

print("SUPERBOT COMPLETO rodando! Ctrl+C pra parar")
bot.polling()