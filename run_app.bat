@echo off
cd /d "%~dp0"
echo Starting AI Universe Explorer (Season 2 - 3D Edition)...

python -c "import streamlit" >nul 2>&1
if %errorlevel%==0 (
    python -m streamlit run app.py --server.port 8501
    goto :end
)

if exist "%USERPROFILE%\anaconda3\python.exe" (
    "%USERPROFILE%\anaconda3\python.exe" -c "import streamlit" >nul 2>&1
    if %errorlevel%==0 (
        "%USERPROFILE%\anaconda3\python.exe" -m streamlit run app.py --server.port 8501
        goto :end
    )
)

py -3.12 -c "import streamlit" >nul 2>&1
if %errorlevel%==0 (
    py -3.12 -m streamlit run app.py --server.port 8501
    goto :end
)

echo.
echo [ERROR] Streamlit was not found in python, Anaconda, or Python 3.12.
echo Install dependencies with: pip install -r requirements.txt
:end
pause
