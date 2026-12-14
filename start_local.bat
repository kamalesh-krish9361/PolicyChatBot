@echo off
setlocal
cd /d "%~dp0"

echo ============================================
echo   DocuAsk - Local Hosting Startup
echo ============================================

if not exist "frontend\dist\index.html" (
    echo [1/3] Building React frontend...
    pushd frontend
    call npm install
    call npm run build
    popd
) else (
    echo [1/3] React build found in frontend\dist.
)

echo [2/3] Applying Django database migrations...
pushd backend
python manage.py migrate --noinput

echo [3/3] Starting DocuAsk server at http://127.0.0.1:8000/
echo Press Ctrl+C to stop the server.
python manage.py runserver 127.0.0.1:8000
popd
