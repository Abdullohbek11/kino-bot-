@echo off
echo Telegram Bot o'rnatilmoqda...
echo.

echo Python virtual environment yaratilmoqda...
python -m venv venv

echo Virtual environment faollashtirilmoqda...
call venv\Scripts\activate.bat

echo Kerakli kutubxonalar o'rnatilmoqda...
pip install -r requirements.txt

echo.
echo Bot tayyor! Ishga tushirish uchun:
echo run.bat faylini ishga tushiring
echo.
pause
