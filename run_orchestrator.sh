#!/bin/bash
# Script para executar o orquestrador VRP no Linux/Mac

echo "===================================="
echo "VRP Orchestrator - Linux/Mac Runner"
echo "===================================="
echo ""

# Verificar se Python está instalado
if ! command -v python3 &> /dev/null; then
    echo "ERRO: Python3 não encontrado!"
    echo "Instale Python 3.8+ e tente novamente."
    exit 1
fi

# Verificar se as dependências estão instaladas
echo "[1/3] Verificando dependências..."
python3 -c "import requests, tqdm" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Instalando dependências..."
    pip3 install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "ERRO: Falha ao instalar dependências!"
        exit 1
    fi
fi
echo "OK - Dependências instaladas"

# Verificar API
echo ""
echo "[2/3] Verificando API..."
python3 check_api.py
if [ $? -ne 0 ]; then
    echo ""
    echo "ERRO: API não está acessível!"
    echo "Inicie a API Spring Boot e tente novamente."
    exit 1
fi

# Executar orquestrador
echo ""
echo "[3/3] Iniciando processamento..."
echo ""
python3 orchestrator.py

echo ""
echo "===================================="
echo "Processamento concluído!"
echo "===================================="
echo ""
echo "Verifique os resultados em:"
echo "- results/processing_report.csv"
echo "- results/logs/execution.log"
echo ""
