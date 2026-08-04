# 🤖 V1 Sistemas — Bot de Discord Profesional

Bot de Discord completo, escalable y listo para producción.  
Construido con **Python 3.12+** y **discord.py 2.x**.

---

## 📋 Características

| Sistema | Descripción |
|---|---|
| 🎉 **Bienvenidas** | Embeds personalizados con variables, colores, imágenes y vista previa |
| 🛡️ **Moderación** | 15+ comandos: ban, kick, mute, warn, clear, slowmode y más |
| 🎫 **Tickets** | Sistema completo con botones, transcripts HTML y logs |
| ⚙️ **Bot Setup** | Panel de configuración para prefijo, actividad, estado, canales y roles |
| 📋 **Logs** | Registro completo en canal de Discord + archivo rotativo |
| 💾 **Datos JSON** | Base de datos ligera con escritura atómica (sin SQLite) |

---

## 🚀 Instalación local

### 1. Clonar el repositorio

```bash
git clone https://github.com/tu-usuario/v1-sistemas.git
cd v1-sistemas/bot
```

### 2. Crear entorno virtual e instalar dependencias

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Configurar variables de entorno

```bash
cp .env.example .env
```

Abre `.env` y completa:

```env
DISCORD_TOKEN=tu_token_real_aquí
PORT=8080
```

> **¿Dónde obtengo el token?**  
> 1. Ve a [Discord Developer Portal](https://discord.com/developers/applications)  
> 2. Crea una aplicación → "Bot" → "Reset Token"  
> 3. Activa los Privileged Intents: `Server Members Intent` y `Message Content Intent`

### 4. Invitar el bot a tu servidor

Genera la URL de invitación en el portal con los permisos:  
`Administrator` (recomendado para todas las funciones) o los permisos individuales necesarios.

### 5. Iniciar el bot

```bash
python main.py
```

---

## ☁️ Despliegue en Render

### 1. Subir el código a GitHub

Sube **solo** los archivos indicados en la sección [¿Qué subir a GitHub?](#-qué-subir-a-github).

### 2. Crear un nuevo servicio en Render

1. Ve a [render.com](https://render.com) → **New** → **Web Service**
2. Conecta tu repositorio de GitHub
3. Configura:
   - **Name:** `v1-sistemas`
   - **Root Directory:** `bot` (si el bot está en una subcarpeta)
   - **Runtime:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python main.py`
4. En **Environment Variables** agrega:
   - `DISCORD_TOKEN` → tu token
   - (No es necesario configurar `PORT`, Render lo inyecta automáticamente)

### 3. Desplegar

Haz clic en **Create Web Service**. Render instalará las dependencias e iniciará el bot.

---

## 🔔 Configurar UptimeRobot

UptimeRobot hace ping al bot cada 5 minutos para mantenerlo despierto en Render (plan gratuito).

1. Ve a [uptimerobot.com](https://uptimerobot.com) → **Add New Monitor**
2. Tipo: **HTTP(s)**
3. URL: `https://tu-servicio.onrender.com/`  
   *(Obtén la URL de tu servicio en el dashboard de Render)*
4. Intervalo: **5 minutes**
5. Guarda el monitor.

---

## 📦 Comandos disponibles

### Slash Commands (solo administradores)

| Comando | Descripción |
|---|---|
| `/bot-setup` | Panel de configuración general del bot |
| `/welcome-setup` | Configurar el sistema de bienvenidas |
| `/tickets-setup` | Configurar el sistema de tickets |

### Comandos de prefijo (moderadores)

| Comando | Descripción |
|---|---|
| `?lock [razón]` | Bloquea el canal actual |
| `?unlock [razón]` | Desbloquea el canal actual |
| `?clear <cantidad>` | Elimina mensajes |
| `?warn @usuario [razón]` | Advierte a un usuario |
| `?warns @usuario` | Muestra advertencias |
| `?delwarn @usuario <#>` | Elimina una advertencia |
| `?kick @usuario [razón]` | Expulsa a un usuario |
| `?ban @usuario [razón]` | Banea a un usuario |
| `?unban <ID o nombre#disc>` | Desbanea a un usuario |
| `?mute @usuario [min] [razón]` | Silencia (timeout de Discord) |
| `?unmute @usuario [razón]` | Quita el silencio |
| `?slowmode <segundos>` | Activa modo lento en el canal |
| `?nick @usuario <apodo>` | Cambia el apodo |
| `?say <mensaje>` | El bot envía un mensaje |
| `?embed <título> \| <desc>` | El bot envía un embed |
| `?role @usuario @rol` | Añade un rol |
| `?removerole @usuario @rol` | Remueve un rol |

---

## 📁 ¿Qué subir a GitHub?

### ✅ SÍ subir

```
bot/
├── cogs/
│   ├── __init__.py
│   ├── moderation.py
│   ├── setup.py
│   ├── tickets.py
│   └── welcome.py
├── config/
│   ├── __init__.py
│   └── constants.py
├── database/
│   ├── __init__.py
│   └── manager.py
├── utils/
│   ├── __init__.py
│   ├── checks.py
│   ├── embeds.py
│   └── logger.py
├── views/
│   ├── __init__.py
│   ├── setup_views.py
│   ├── ticket_views.py
│   └── welcome_views.py
├── .env.example       ← Sí (sin valores reales)
├── .gitignore
├── keep_alive.py
├── main.py
├── README.md
└── requirements.txt
```

### ❌ NO subir

```
.env                   ← Contiene el token (secreto)
data/*.json            ← Datos del servidor (se generan en runtime)
logs/                  ← Archivos de log
__pycache__/
venv/
```

---

## 🔄 Actualizar el bot

```bash
# En local
git pull origin main
pip install -r requirements.txt --upgrade
python main.py

# En Render: push a GitHub → Render redeploya automáticamente
```

---

## 🛠️ Estructura del proyecto

```
bot/
├── cogs/          # Módulos de funcionalidades (Moderación, Tickets, etc.)
├── views/         # Interfaces de usuario (Botones, Modals, Selects)
├── utils/         # Herramientas reutilizables (embeds, logger, checks)
├── database/      # Gestor JSON con escritura atómica
├── config/        # Constantes globales
├── logs/          # Archivos de log (generados en runtime)
├── data/          # Archivos JSON de datos (generados en runtime)
├── main.py        # Punto de entrada del bot
├── keep_alive.py  # Servidor Flask para UptimeRobot
└── requirements.txt
```

---

## 📄 Licencia

MIT — Libre para uso personal y comercial.
