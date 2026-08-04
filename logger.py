"""
Sistema de logging para V1 Sistemas.
Registra eventos en consola, archivo y canal de Discord.
"""

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from datetime import datetime

import discord

from config.constants import COLOR_ERROR, COLOR_LOG

# ──────────────────────────────────────────────
# Configuración del logger de Python
# ──────────────────────────────────────────────
RUTA_LOGS = Path(__file__).parent.parent / "logs"
RUTA_LOGS.mkdir(parents=True, exist_ok=True)

FORMATO = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
FORMATO_FECHA = "%Y-%m-%d %H:%M:%S"


def configurar_logging(nivel: int = logging.INFO) -> None:
    """Inicializa los handlers de logging al arrancar el bot."""
    logger_raiz = logging.getLogger()
    logger_raiz.setLevel(nivel)

    # Evitar duplicar handlers si se llama más de una vez
    if logger_raiz.handlers:
        return

    formatter = logging.Formatter(FORMATO, datefmt=FORMATO_FECHA)

    # Handler de consola
    consola = logging.StreamHandler(sys.stdout)
    consola.setFormatter(formatter)
    logger_raiz.addHandler(consola)

    # Handler de archivo con rotación (5 MB × 5 archivos)
    archivo = RotatingFileHandler(
        RUTA_LOGS / "bot.log",
        maxBytes=5 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )
    archivo.setFormatter(formatter)
    logger_raiz.addHandler(archivo)

    # Silenciar loggers ruidosos de terceros
    logging.getLogger("discord").setLevel(logging.WARNING)
    logging.getLogger("discord.http").setLevel(logging.WARNING)
    logging.getLogger("asyncio").setLevel(logging.WARNING)


# ──────────────────────────────────────────────
# Logger de Discord (envío a canal)
# ──────────────────────────────────────────────

async def enviar_log_discord(
    bot: discord.Client,
    guild_id: int,
    canal_id: int | None,
    embed: discord.Embed,
) -> None:
    """
    Envía un embed de log al canal configurado del servidor.
    Falla silenciosamente si el canal no existe o no hay permisos.
    """
    if not canal_id:
        return
    try:
        canal = bot.get_channel(canal_id) or await bot.fetch_channel(canal_id)
        if isinstance(canal, discord.TextChannel):
            await canal.send(embed=embed)
    except (discord.Forbidden, discord.NotFound, discord.HTTPException) as e:
        logging.getLogger(__name__).warning(
            f"[LOG-DISCORD] No se pudo enviar log al canal {canal_id}: {e}"
        )


async def log_accion(
    bot: discord.Client,
    guild: discord.Guild,
    embed: discord.Embed,
) -> None:
    """
    Obtiene el canal de logs del servidor y envía el embed.
    Requiere que la DB esté disponible.
    """
    from database.manager import db
    from config.constants import ARCHIVO_CONFIG

    canal_id = await db.obtener(ARCHIVO_CONFIG, str(guild.id), {})
    canal_id = canal_id.get("canal_logs") if isinstance(canal_id, dict) else None
    await enviar_log_discord(bot, guild.id, canal_id, embed)
