@echo off
REM Script batch para executar o orquestrador VRP no Windows

echo ====================================
echo VRP Orchestrator - Windows Runner
echo ====================================
echo.

REM Verificar se Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ERRO: Python nao encontrado!
    echo Instale Python 3.8+ e tente novamente.
    pause
    exit /b 1
)

REM Verificar se as dependências estão instaladas
echo [1/3] Verificando dependencias...
python -c "import requests, tqdm" >nul 2>&1
if errorlevel 1 (
    echo Instalando dependencias...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ERRO: Falha ao instalar dependencias!
        pause
        exit /b 1
    )
)
echo OK - Dependencias instaladas

REM Verificar API
echo.
echo [2/3] Verificando API...
python check_api.py
if errorlevel 1 (
    echo.
    echo ERRO: API nao esta acessivel!
    echo Inicie a API Spring Boot e tente novamente.
    pause
    exit /b 1
)

REM Executar orquestrador
echo.
echo [3/3] Iniciando processamento...
echo.
python orchestrator.py

echo.
echo ====================================
echo Processamento concluido!
echo ====================================
echo.
echo Verifique os resultados em:
echo - results/processing_report.csv
echo - results/logs/execution.log
echo.
pause
