# Kino Bot

Professional Telegram bot kino va seriallarni boshqarish va tarqatish uchun.

## 🚀 Xususiyatlar

### 👤 Foydalanuvchi imkoniyatlari:
- **Majburiy obuna tekshiruvi** - adminlar tomonidan belgilangan kanallarga obuna bo'lish
- **Kod orqali qidirish** - kino kodini kiritib video olish
- **Maxfiy kanallar** - qo'shilish so'rovi yuborish va admin qabul qilishini kutish

### 👨‍💼 Admin paneli:
- **Kino/Serial boshqaruv** - qo'shish, o'chirish, tahrirlash
- **Kanal boshqaruv** - majburiy obuna kanallarini boshqarish
- **Foydalanuvchi boshqaruv** - bloklash, ozod qilish
- **Statistika** - bot ishlash ma'lumotlari

## 📦 O'rnatish

### macOS/Linux uchun:
```bash
# Virtual environment yaratish
python3 -m venv venv
source venv/bin/activate

# Kutubxonalarni o'rnatish
pip install -r requirements.txt

# .env fayli yaratish
cat > .env << EOF
BOT_TOKEN=1234567890:AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
ADMIN_IDS=123456789,987654321
DB_HOST=localhost
DB_PORT=5432
DB_USER=bot_user
DB_PASSWORD=your_strong_password
DB_NAME=hd_kinolar_bot
EOF
# .env faylini tahrirlang va o'z qiymatlaringizni kiriting

# PostgreSQL o'rnatish (macOS)
brew install postgresql
brew services start postgresql

# Database yaratish
createdb hd_kinolar_bot
psql hd_kinolar_bot -c "CREATE USER bot_user WITH PASSWORD 'your_password';"
psql hd_kinolar_bot -c "GRANT ALL PRIVILEGES ON DATABASE hd_kinolar_bot TO bot_user;"

# Botni ishga tushirish
python main.py
```

### Windows'da O'rnatish

### 1. Python o'rnatish
- [Python 3.8+](https://www.python.org/downloads/) ni o'rnating
- O'rnatish paytida "Add Python to PATH" ni belgilang

### 2. PostgreSQL o'rnatish
- [PostgreSQL](https://www.postgresql.org/download/windows/) ni o'rnating
- Parol va port (5432) ni eslab qoling

### 3. Bot kodini o'rnatish
```cmd
# Loyiha papkasiga o'ting
cd C:\path\to\your\project

# setup.bat faylini ishga tushiring
setup.bat
```

### 4. Database sozlash
PostgreSQL'da yangi database yarating:
```sql
CREATE DATABASE hd_kinolar_bot;
CREATE USER bot_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE hd_kinolar_bot TO bot_user;
```

### 5. Environment sozlash
`.env` fayli yarating va quyidagilarni to'ldiring:
```env
BOT_TOKEN=1234567890:AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
ADMIN_IDS=123456789,987654321
DB_HOST=localhost
DB_PORT=5432
DB_USER=bot_user
DB_PASSWORD=your_password
DB_NAME=hd_kinolar_bot
```

### 6. Botni ishga tushirish
```cmd
run.bat
```

## 📁 Loyiha strukturasi

```
hd-kinolar-bot/
├── main.py                 # Asosiy fayl
├── config.py              # Konfiguratsiya
├── database.py            # Database operatsiyalari
├── requirements.txt       # Python kutubxonalari
├── setup.bat             # Windows o'rnatish skripti
├── run.bat               # Windows ishga tushirish skripti
├── README.md             # Hujjat
│
├── handlers/             # Handler'lar
│   ├── user.py          # Foydalanuvchi handler'lari
│   └── admin.py         # Admin handler'lari
│
├── keyboards/           # Keyboard'lar
│   ├── inline.py       # Inline keyboard'lar
│   └── reply.py        # Reply keyboard'lar
│
├── middlewares/        # Middleware'lar
│   ├── subscription.py # Obuna tekshiruvi
│   └── admin.py        # Admin huquqlar
│
└── utils/              # Qo'shimcha vositalar
    └── (utils papkasi o'chirilgan)
```

## 🔧 Foydalanish

### Foydalanuvchi komandalar:
- `/start` - Botni ishga tushirish
- Kino kodi yuboring - Masalan: `1001`

### Admin komandalar:
- "👨‍💼 Admin panel" tugmasi
- Kino qo'shish/o'chirish
- Kanal boshqarish
- Foydalanuvchi boshqarish

## 🚀 Production'ga deploy qilish

### macOS/Linux Server uchun:
```bash
# Systemd service yaratish
sudo nano /etc/systemd/system/hd-kinolar-bot.service
```

```ini
[Unit]
Description=HD Kinolar Telegram Bot
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/hd-kinolar-bot
ExecStart=/home/ubuntu/hd-kinolar-bot/venv/bin/python main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# Service'ni ishga tushirish
sudo systemctl daemon-reload
sudo systemctl enable hd-kinolar-bot
sudo systemctl start hd-kinolar-bot
```

### Windows Server uchun:
1. **Windows Service** yarating
2. **Task Scheduler** dan avtomatik ishga tushirish
3. **Nginx** orqali reverse proxy
4. **SSL sertifikat** o'rnating

### Service yaratish:
```cmd
# NSSM (Non-Sucking Service Manager) o'rnating
# https://nssm.cc/download

# Service yarating
nssm install HDKinolarBot
nssm set HDKinolarBot Application C:\path\to\python.exe
nssm set HDKinolarBot AppParameters C:\path\to\main.py
nssm set HDKinolarBot AppDirectory C:\path\to\project
nssm start HDKinolarBot
```

## 📊 Monitoring

### macOS/Linux:
```bash
# Service holatini ko'rish
sudo systemctl status hd-kinolar-bot

# Log'larni ko'rish
sudo journalctl -u hd-kinolar-bot -f

# Database backup
pg_dump hd_kinolar_bot > backup.sql
```

### Windows:
```cmd
# Service holatini ko'rish
sc query HDKinolarBot

# Log'larni ko'rish
# Event Viewer > Windows Logs > Application
```

## 🛡️ Xavfsizlik

- Environment o'zgaruvchilarni himoya qiling
- Database parollarini kuchli qiling
- Admin ID'larni e'tiborli tanlang
- Regular backup oling

## 📞 Yordam va Aloqa

- **Telegram:** [@RAKHMONOV_ABDULLOH](https://t.me/RAKHMONOV_ABDULLOH)
- **Telefon:** +998974415747
- **Email:** abdullohr323@gmail.com
- **GitHub Issues:** Loyiha muammolari uchun

---

**Kino Bot** - Professional kino tarqatish boti 🎬

---

# Film Bot

## 🚀 Features

### 👤 User capabilities:
- **Mandatory subscription check** - subscribe to channels specified by admins
- **Search by code** - enter movie code to get video
- **Private channels** - send join request and wait for admin approval

### 👨‍💼 Admin panel:
- **Movie/Series management** - add, delete, edit
- **Channel management** - manage mandatory subscription channels
- **User management** - block, unblock users
- **Statistics** - bot usage data

## 📦 Installation

### For macOS/Linux:
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cat > .env << EOF
BOT_TOKEN=1234567890:AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
ADMIN_IDS=123456789,987654321
DB_HOST=localhost
DB_PORT=5432
DB_USER=bot_user
DB_PASSWORD=your_strong_password
DB_NAME=hd_kinolar_bot
EOF
# Edit .env file and enter your values

# Install PostgreSQL (macOS)
brew install postgresql
brew services start postgresql

# Create database
createdb hd_kinolar_bot
psql hd_kinolar_bot -c "CREATE USER bot_user WITH PASSWORD 'your_password';"
psql hd_kinolar_bot -c "GRANT ALL PRIVILEGES ON DATABASE hd_kinolar_bot TO bot_user;"

# Run bot
python main.py
```

### For Windows:
1. Install [Python 3.8+](https://www.python.org/downloads/)
2. Install [PostgreSQL](https://www.postgresql.org/download/windows/)
3. Run `setup.bat`
4. Create `.env` file with your settings
5. Run `run.bat`

## 🔧 Usage

### User commands:
- `/start` - Start bot
- Send movie code - Example: `1001`

### Admin commands:
- "👨‍💼 Admin panel" button
- Add/delete movies
- Channel management
- User management

## 📞 Help and Contact

- **Telegram:** [@RAKHMONOV_ABDULLOH](https://t.me/RAKHMONOV_ABDULLOH)
- **Phone:** +998974415747
- **Email:** abdullohr323@gmail.com
- **GitHub Issues:** For project issues

---

**Film Bot** - Professional movie distribution bot 🎬