import os
import random
import time
from datetime import datetime, timedelta

import telebot
from telebot import types

# ============================================================
# CONFIGURAÇÃO
# ============================================================

TOKEN = "8832824886:AAFTzYVJeG6XlvG1IVJTxWKDGgASgGWZzW4"

bot = telebot.TeleBot(TOKEN, parse_mode="HTML")


# ============================================================
# BANCO SIMPLES EM MEMÓRIA
# ============================================================

xp_users = {}
warnings = {}


# ============================================================
# FUNÇÕES AUXILIARES
# ============================================================

def get_name(user):
    if user.first_name:
        return user.first_name
    return "Usuário"


def is_admin(chat_id, user_id):
    try:
        member = bot.get_chat_member(chat_id, user_id)
        return member.status in ("administrator", "creator")
    except Exception:
        return False


def get_target(message):
    """
    Pega o usuário respondido pela mensagem.
    """

    if not message.reply_to_message:
        return None

    return message.reply_to_message.from_user


def admin_only(message):
    if not is_admin(message.chat.id, message.from_user.id):
        bot.reply_to(
            message,
            "❌ <b>Apenas administradores podem usar esse comando.</b>"
        )
        return False

    return True


def add_xp(message, amount=10):
    user = message.from_user
    user_id = user.id

    if user_id not in xp_users:
        xp_users[user_id] = {
            "name": get_name(user),
            "xp": 0,
            "level": 1
        }

    xp_users[user_id]["name"] = get_name(user)
    xp_users[user_id]["xp"] += amount

    xp = xp_users[user_id]["xp"]
    old_level = xp_users[user_id]["level"]

    new_level = (xp // 100) + 1
    xp_users[user_id]["level"] = new_level

    if new_level > old_level:
        bot.reply_to(
            message,
            f"🎉 <b>Parabéns, {get_name(user)}!</b>\n\n"
            f"⭐ Você chegou ao <b>nível {new_level}</b>!"
        )


# ============================================================
# START
# ============================================================

@bot.message_handler(commands=["start"])
def start(message):
    bot.reply_to(
        message,
        "🤖 <b>Bot iniciado!</b>\n\n"
        "Digite /ajuda para ver os comandos."
    )


# ============================================================
# AJUDA
# ============================================================

@bot.message_handler(commands=["ajuda", "help"])
def ajuda(message):
    texto = """
🤖 <b>COMANDOS DO BOT</b>

🎮 <b>BRINCADEIRAS</b>

/dado - Rola um dado
/moeda - Cara ou coroa
/8ball - Pergunta para a bola mágica
/roleta - Roleta da sorte
/adivinhar - Jogo de adivinhação

⭐ <b>NÍVEIS</b>

/nivel - Mostra seu nível
/ranking - Ranking de XP

🛡️ <b>ADMINISTRAÇÃO</b>

/ban - Banir usuário
/unban - Desbanir usuário
/kick - Expulsar usuário
/mute - Suspender usuário
/unmute - Retirar suspensão
/warn - Dar advertência

👋 O bot também envia mensagens automáticas
quando alguém entra ou sai do grupo.
"""

    bot.reply_to(message, texto)


# ============================================================
# BRINCADEIRA 1 - DADO
# ============================================================

@bot.message_handler(commands=["dado"])
def dado(message):
    numero = random.randint(1, 6)

    bot.reply_to(
        message,
        f"🎲 <b>O dado caiu em:</b> {numero}"
    )

    add_xp(message, 10)


# ============================================================
# BRINCADEIRA 2 - MOEDA
# ============================================================

@bot.message_handler(commands=["moeda"])
def moeda(message):
    resultado = random.choice(["🪙 Cara", "🪙 Coroa"])

    bot.reply_to(
        message,
        f"🪙 <b>Resultado:</b> {resultado}"
    )

    add_xp(message, 10)


# ============================================================
# BRINCADEIRA 3 - BOLA MÁGICA
# ============================================================

@bot.message_handler(commands=["8ball"])
def oito_bola(message):
    respostas = [
        "🎱 Com certeza!",
        "🎱 Sim!",
        "🎱 Provavelmente.",
        "🎱 Talvez...",
        "🎱 Não conte com isso.",
        "🎱 Acho que não.",
        "🎱 Não!",
        "🎱 O futuro ainda não sabe."
    ]

    resposta = random.choice(respostas)

    bot.reply_to(
        message,
        f"<b>🎱 Bola Mágica</b>\n\n{resposta}"
    )

    add_xp(message, 10)


# ============================================================
# BRINCADEIRA 4 - ROLETA
# ============================================================

@bot.message_handler(commands=["roleta"])
def roleta(message):
    resultados = [
        "😎 Você ganhou!",
        "😂 Você perdeu!",
        "🔥 JACKPOT!",
        "😈 Quase!",
        "🍀 Hoje você está com sorte!",
        "💀 A roleta te escolheu..."
    ]

    resultado = random.choice(resultados)

    bot.reply_to(
        message,
        f"🎰 <b>Roleta</b>\n\n{resultado}"
    )

    add_xp(message, 15)


# ============================================================
# BRINCADEIRA 5 - ADIVINHAÇÃO
# ============================================================

@bot.message_handler(commands=["adivinhar"])
def adivinhar(message):
    numero = random.randint(1, 10)

    bot.reply_to(
        message,
        "🧠 <b>Jogo de adivinhação!</b>\n\n"
        "Pense em um número de 1 a 10...\n"
        f"🤔 Eu escolho: <b>{numero}</b>"
    )

    add_xp(message, 15)


# ============================================================
# SISTEMA DE NÍVEL
# ============================================================

@bot.message_handler(commands=["nivel"])
def nivel(message):
    user_id = message.from_user.id

    if user_id not in xp_users:
        xp_users[user_id] = {
            "name": get_name(message.from_user),
            "xp": 0,
            "level": 1
        }

    dados = xp_users[user_id]

    xp = dados["xp"]
    level = dados["level"]

    xp_proximo = level * 100
    faltam = xp_proximo - xp

    bot.reply_to(
        message,
        f"⭐ <b>PERFIL</b>\n\n"
        f"👤 Nome: <b>{get_name(message.from_user)}</b>\n"
        f"🏆 Nível: <b>{level}</b>\n"
        f"✨ XP: <b>{xp}</b>\n"
        f"📈 Próximo nível: <b>{faltam} XP</b>"
    )


# ============================================================
# RANKING
# ============================================================

@bot.message_handler(commands=["ranking"])
def ranking(message):
    if not xp_users:
        bot.reply_to(message, "📊 Ainda não existe ninguém no ranking.")
        return

    ranking_lista = sorted(
        xp_users.values(),
        key=lambda x: x["xp"],
        reverse=True
    )

    texto = "🏆 <b>RANKING DE XP</b>\n\n"

    for posicao, usuario in enumerate(ranking_lista[:10], start=1):
        texto += (
            f"{posicao}º - "
            f"<b>{usuario['name']}</b> "
            f"⭐ Nível {usuario['level']} "
            f"({usuario['xp']} XP)\n"
        )

    bot.reply_to(message, texto)


# ============================================================
# ADMIN - BAN
# ============================================================

@bot.message_handler(commands=["ban"])
def ban(message):
    if not admin_only(message):
        return

    target = get_target(message)

    if not target:
        bot.reply_to(
            message,
            "❌ Responda à mensagem da pessoa que deseja banir."
        )
        return

    if is_admin(message.chat.id, target.id):
        bot.reply_to(
            message,
            "❌ Não posso banir um administrador."
        )
        return

    try:
        bot.ban_chat_member(
            message.chat.id,
            target.id
        )

        bot.reply_to(
            message,
            f"🔨 <b>{get_name(target)}</b> foi banido."
        )

    except Exception as e:
        bot.reply_to(
            message,
            f"❌ Não consegui banir o usuário.\n\n<code>{e}</code>"
        )


# ============================================================
# ADMIN - UNBAN
# ============================================================

@bot.message_handler(commands=["unban"])
def unban(message):
    if not admin_only(message):
        return

    target = get_target(message)

    if not target:
        bot.reply_to(
            message,
            "❌ Responda à mensagem do usuário."
        )
        return

    try:
        bot.unban_chat_member(
            message.chat.id,
            target.id,
            only_if_banned=True
        )

        bot.reply_to(
            message,
            f"✅ <b>{get_name(target)}</b> foi desbanido."
        )

    except Exception as e:
        bot.reply_to(
            message,
            f"❌ Erro ao desbanir.\n\n<code>{e}</code>"
        )


# ============================================================
# ADMIN - KICK
# ============================================================

@bot.message_handler(commands=["kick"])
def kick(message):
    if not admin_only(message):
        return

    target = get_target(message)

    if not target:
        bot.reply_to(
            message,
            "❌ Responda à mensagem da pessoa que deseja expulsar."
        )
        return

    if is_admin(message.chat.id, target.id):
        bot.reply_to(
            message,
            "❌ Não posso expulsar um administrador."
        )
        return

    try:
        bot.ban_chat_member(
            message.chat.id,
            target.id
        )

        bot.unban_chat_member(
            message.chat.id,
            target.id
        )

        bot.reply_to(
            message,
            f"👢 <b>{get_name(target)}</b> foi expulso."
        )

    except Exception as e:
        bot.reply_to(
            message,
            f"❌ Erro ao expulsar.\n\n<code>{e}</code>"
        )


# ============================================================
# ADMIN - MUTE / SUSPENSÃO
# ============================================================

@bot.message_handler(commands=["mute"])
def mute(message):
    if not admin_only(message):
        return

    target = get_target(message)

    if not target:
        bot.reply_to(
            message,
            "❌ Responda à mensagem da pessoa que deseja suspender.\n\n"
            "Exemplo:\n"
            "<code>/mute 10 spam</code>"
        )
        return

    if is_admin(message.chat.id, target.id):
        bot.reply_to(
            message,
            "❌ Não posso suspender um administrador."
        )
        return

    partes = message.text.split(maxsplit=2)

    minutos = 10
    motivo = "Não informado"

    if len(partes) >= 2:
        try:
            minutos = int(partes[1])
        except ValueError:
            bot.reply_to(
                message,
                "❌ O tempo precisa ser um número.\n\n"
                "Exemplo: <code>/mute 10 spam</code>"
            )
            return

    if len(partes) >= 3:
        motivo = partes[2]

    if minutos <= 0:
        bot.reply_to(message, "❌ O tempo deve ser maior que zero.")
        return

    try:
        until = datetime.now() + timedelta(minutes=minutos)

        permissions = types.ChatPermissions(
            can_send_messages=False
        )

        bot.restrict_chat_member(
            message.chat.id,
            target.id,
            permissions=permissions,
            until_date=until
        )

        bot.reply_to(
            message,
            f"🔇 <b>SUSPENSÃO APLICADA</b>\n\n"
            f"👤 Usuário: <b>{get_name(target)}</b>\n"
            f"⏱️ Tempo: <b>{minutos} minutos</b>\n"
            f"📝 Motivo: <b>{motivo}</b>"
        )

    except Exception as e:
        bot.reply_to(
            message,
            f"❌ Não consegui suspender o usuário.\n\n"
            f"<code>{e}</code>"
        )


# ============================================================
# ADMIN - UNMUTE
# ============================================================

@bot.message_handler(commands=["unmute"])
def unmute(message):
    if not admin_only(message):
        return

    target = get_target(message)

    if not target:
        bot.reply_to(
            message,
            "❌ Responda à mensagem do usuário."
        )
        return

    try:
        permissions = types.ChatPermissions(
            can_send_messages=True,
            can_send_audios=True,
            can_send_documents=True,
            can_send_photos=True,
            can_send_videos=True,
            can_send_video_notes=True,
            can_send_voice_notes=True,
            can_send_polls=True,
            can_send_other_messages=True,
            can_add_web_page_previews=True
        )

        bot.restrict_chat_member(
            message.chat.id,
            target.id,
            permissions=permissions
        )

        bot.reply_to(
            message,
            f"🔊 <b>{get_name(target)}</b> pode falar novamente."
        )

    except Exception as e:
        bot.reply_to(
            message,
            f"❌ Erro ao retirar suspensão.\n\n"
            f"<code>{e}</code>"
        )


# ============================================================
# ADMIN - WARN
# ============================================================

@bot.message_handler(commands=["warn"])
def warn(message):
    if not admin_only(message):
        return

    target = get_target(message)

    if not target:
        bot.reply_to(
            message,
            "❌ Responda à mensagem do usuário."
        )
        return

    partes = message.text.split(maxsplit=1)
    motivo = partes[1] if len(partes) > 1 else "Não informado"

    key = (message.chat.id, target.id)

    warnings[key] = warnings.get(key, 0) + 1

    quantidade = warnings[key]

    bot.reply_to(
        message,
        f"⚠️ <b>ADVERTÊNCIA</b>\n\n"
        f"👤 Usuário: <b>{get_name(target)}</b>\n"
        f"📊 Advertências: <b>{quantidade}</b>\n"
        f"📝 Motivo: <b>{motivo}</b>"
    )


# ============================================================
# MENSAGEM DE BOAS-VINDAS
# ============================================================

@bot.message_handler(content_types=["new_chat_members"])
def boas_vindas(message):
    for user in message.new_chat_members:
        bot.send_message(
            message.chat.id,
            f"🎉 <b>Bem-vindo(a), {get_name(user)}!</b>\n\n"
            f"👋 Seja muito bem-vindo(a) ao grupo!\n"
            f"🎮 Use /ajuda para conhecer o bot."
        )


# ============================================================
# MENSAGEM DE SAÍDA
# ============================================================

@bot.message_handler(content_types=["left_chat_member"])
def despedida(message):
    user = message.left_chat_member

    bot.send_message(
        message.chat.id,
        f"👋 <b>{get_name(user)}</b> saiu do grupo.\n\n"
        f"Até mais! 🥲"
    )


# ============================================================
# GANHO DE XP POR MENSAGEM
# ============================================================

@bot.message_handler(
    content_types=[
        "text",
        "photo",
        "video",
        "audio",
        "document",
        "sticker"
    ]
)
def mensagens(message):
    # Ignora comandos
    if message.text and message.text.startswith("/"):
        return

    add_xp(message, 5)


# ============================================================
# INICIAR BOT
# ============================================================

print("🤖 Bot iniciado com sucesso!")

while True:
    try:
        bot.infinity_polling(
            timeout=60,
            long_polling_timeout=30
        )

    except Exception as e:
        print(f"❌ Erro no bot: {e}")
        print("🔄 Reiniciando em 5 segundos...")
        time.sleep(5)