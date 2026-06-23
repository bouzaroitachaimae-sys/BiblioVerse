@echo off
echo ============================================
echo   BiblioVerse - Installation
echo ============================================
echo.

echo [1/5] Creation de l'environnement virtuel...
python -m venv venv

echo [2/5] Activation du venv...
call venv\Scripts\activate.bat

echo [3/5] Installation des dependances...
pip install -r requirements.txt

echo [4/5] Migrations (creation de la base SQLite)...
python manage.py makemigrations accounts books rentals
python manage.py migrate

echo [5/5] Chargement des donnees de demo...
python manage.py seed

echo.
echo ============================================
echo   Installation terminee !
echo   Comptes demo :
echo     Admin    : admin / admin123
echo     User     : marie / user123
echo ============================================
echo.
echo Lancement du serveur...
python manage.py runserver
pause
