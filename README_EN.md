# Film Bot

Professional Telegram bot for managing and distributing movies and series.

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

### For Windows Installation

#### 1. Install Python
- Install [Python 3.8+](https://www.python.org/downloads/)
- Check "Add Python to PATH" during installation

#### 2. Install PostgreSQL
- Install [PostgreSQL](https://www.postgresql.org/download/windows/)
- Remember password and port (5432)

#### 3. Install bot code
```cmd
# Navigate to project folder
cd C:\path\to\your\project

# Run setup.bat
setup.bat
```

#### 4. Database setup
Create new database in PostgreSQL:
```sql
CREATE DATABASE hd_kinolar_bot;
CREATE USER bot_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE hd_kinolar_bot TO bot_user;
```

#### 5. Environment setup
Create `.env` file and fill in the following:
```env
BOT_TOKEN=1234567890:AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
ADMIN_IDS=123456789,987654321
DB_HOST=localhost
DB_PORT=5432
DB_USER=bot_user
DB_PASSWORD=your_password
DB_NAME=hd_kinolar_bot
```

#### 6. Run bot
```cmd
run.bat
```

## 📁 Project Structure

```
film-bot/
├── main.py                 # Main file
├── config.py              # Configuration
├── database.py            # Database operations
├── requirements.txt       # Python libraries
├── setup.bat             # Windows installation script
├── run.bat               # Windows run script
├── README.md             # Documentation
│
├── handlers/             # Handlers
│   ├── user.py          # User handlers
│   └── admin.py         # Admin handlers
│
├── keyboards/           # Keyboards
│   ├── inline.py       # Inline keyboards
│   └── reply.py        # Reply keyboards
│
├── middlewares/        # Middlewares
│   ├── subscription.py # Subscription check
│   └── admin.py        # Admin permissions
│
└── utils/              # Additional tools
    └── (utils folder removed)
```

## 🔧 Usage

### User commands:
- `/start` - Start bot
- Send movie code - Example: `1001`

### Admin commands:
- "👨‍💼 Admin panel" button
- Add/delete movies
- Channel management
- User management

## 🚀 Production Deployment

### For macOS/Linux Server:
```bash
# Create systemd service
sudo nano /etc/systemd/system/film-bot.service
```

```ini
[Unit]
Description=Film Bot
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/film-bot
ExecStart=/home/ubuntu/film-bot/venv/bin/python main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# Start service
sudo systemctl daemon-reload
sudo systemctl enable film-bot
sudo systemctl start film-bot
```

### For Windows Server:
1. Create **Windows Service**
2. **Task Scheduler** for auto-start
3. **Nginx** reverse proxy
4. Install **SSL certificate**

### Service creation:
```cmd
# Install NSSM (Non-Sucking Service Manager)
# https://nssm.cc/download

# Create service
nssm install FilmBot
nssm set FilmBot Application C:\path\to\python.exe
nssm set FilmBot AppParameters C:\path\to\main.py
nssm set FilmBot AppDirectory C:\path\to\project
nssm start FilmBot
```

## 📊 Monitoring

### macOS/Linux:
```bash
# Check service status
sudo systemctl status film-bot

# View logs
sudo journalctl -u film-bot -f

# Database backup
pg_dump hd_kinolar_bot > backup.sql
```

### Windows:
```cmd
# Check service status
sc query FilmBot

# View logs
# Event Viewer > Windows Logs > Application
```

## 🛡️ Security

- Protect environment variables
- Use strong database passwords
- Carefully select Admin IDs
- Take regular backups

## 📞 Help and Contact

- **Telegram:** [@RAKHMONOV_ABDULLOH](https://t.me/RAKHMONOV_ABDULLOH)
- **Phone:** +998974415747
- **Email:** abdullohr323@gmail.com
- **GitHub Issues:** For project issues

---

**Film Bot** - Professional movie distribution bot 🎬
