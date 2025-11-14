# Quick Start Guide

Guia rápido para começar a usar o orquestrador VRP.

## 1. Instalação Rápida

```bash
# Instalar dependências
pip install -r requirements.txt
```

## 2. Verificar API

```bash
# Verificar se a API está rodando
python check_api.py
```

Se a API não estiver rodando, inicie-a primeiro:

```bash
# No diretório do projeto Spring Boot
mvn spring-boot:run
# ou
java -jar target/sccvrp-api.jar
```

## 3. Testar com Instância de Exemplo

```bash
# Testar parser e mapper com arquivo de exemplo
python test_single_instance.py instances/example.dat
```

Isso irá:
- Parse do arquivo .dat
- Mapear para JSON da API
- Salvar resultado em `test_output_example.json`

## 4. Adicionar Suas Instâncias

Coloque seus arquivos `.dat` na pasta `instances/`:

```
instances/
├── example.dat          (arquivo de exemplo)
├── instance_001.dat     (suas instâncias)
├── instance_002.dat
└── ...
```

## 5. Processar Todas as Instâncias

```bash
python orchestrator.py
```

O orquestrador irá:
- Processar todas as instâncias em `instances/`
- Salvar resultados em `results/result_*.json`
- Gerar relatório em `results/processing_report.csv`
- Gerar logs em `results/logs/execution.log`

## 6. Visualizar Resultados

### Relatório CSV

Abra `results/processing_report.csv` no Excel ou editor de texto:

```csv
instance,status,cost_combined,cost_sep1,cost_sep2,processing_time_seconds,timestamp
instance_001,SUCCESS,1234.56,678.90,555.66,12.34,2025-01-14T10:30:15
instance_002,SUCCESS,2345.67,890.12,1455.55,15.67,2025-01-14T10:30:30
```

### Logs

Visualize logs detalhados:

```bash
# Windows
type results\logs\execution.log

# Linux/Mac
cat results/logs/execution.log
```

### Resultados JSON

Cada instância tem seu resultado em `results/result_NOME.json`:

```json
{
  "solutions": {
    "combined": {
      "totalCost": 1234.56,
      "routes": [...]
    },
    "sep1": {...},
    "sep2": {...}
  }
}
```

## 7. Continuar Processamento Interrompido

Se o processamento for interrompido, basta executar novamente:

```bash
python orchestrator.py
```

O orquestrador automaticamente:
- Detecta instâncias já processadas
- Pula instâncias completas
- Continua do ponto de parada

## Comandos Úteis

```bash
# Verificar API
python check_api.py

# Testar uma instância
python test_single_instance.py instances/minha_instancia.dat

# Processar todas
python orchestrator.py

# Limpar resultados anteriores (cuidado!)
# Windows:
del /Q results\*.json
del /Q results\*.csv

# Linux/Mac:
rm results/*.json
rm results/*.csv
```

## Configuração Personalizada

Crie um arquivo `.env` para configurações customizadas:

```bash
# Copiar exemplo
cp .env.example .env

# Editar configurações
# Windows: notepad .env
# Linux/Mac: nano .env
```

Exemplo de `.env`:

```
API_BASE_URL=http://meu-servidor:8080
API_TIMEOUT=600
MAX_RETRIES=5
```

## Solução Rápida de Problemas

### API não está acessível

```
python check_api.py
```

Se falhar, verifique se a API Spring Boot está rodando.

### Erro de parse

```
python test_single_instance.py instances/problema.dat
```

Verifique os logs detalhados para identificar o problema no arquivo .dat.

### Timeout

Aumente o timeout em `config.py`:

```python
API_TIMEOUT = 600  # 10 minutos
```

## Próximos Passos

- Leia o [README.md](README.md) completo para detalhes
- Verifique `results/processing_report.csv` para análise dos resultados
- Customize `config.py` conforme necessário

## Suporte

Para problemas ou dúvidas, verifique:
1. Logs em `results/logs/execution.log`
2. README.md completo
3. Código-fonte comentado
