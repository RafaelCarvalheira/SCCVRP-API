# Guia de Uso - Orquestrador VRP

## ✅ Verificação - Tudo Pronto!

Seu projeto está configurado com:
- ✅ **13 instâncias** detectadas em `instances/`
- ✅ **Parser validado** e funcionando
- ✅ **Mapper validado** - formato JSON correto
- ✅ Estrutura de pastas criada
- ✅ **Aceita ambos os formatos**: `vrps_1L.dat` e `vrps_8002.dat` (com ou sem "L")

## 🚀 Como Executar

### 1. Verificar se a API está rodando

```bash
python check_api.py
```

Se a API não estiver rodando, inicie-a primeiro no diretório do Spring Boot:
```bash
mvn spring-boot:run
```

### 2. Testar uma única instância (opcional)

```bash
python test_single_instance.py instances/vrps_1L.dat
```

Isso irá:
- Fazer parse do arquivo .dat
- Converter para JSON
- Salvar em `test_output_vrps_1L.json`

### 3. Processar todas as instâncias

```bash
python orchestrator.py
```

**Ou use o script auxiliar:**

Windows:
```bash
run_orchestrator.bat
```

Linux/Mac:
```bash
chmod +x run_orchestrator.sh
./run_orchestrator.sh
```

## 📊 Resultados

Após a execução, você terá:

### Resultados JSON
```
results/
├── result_vrps_1L.json
├── result_vrps_2L.json
├── ...
└── result_vrps_12L.json
```

**Estrutura de cada JSON:**
```json
{
  "metadata": {
    "instance_name": "vrps_1L",
    "instance_id": "1",
    "processing_time_seconds": 12.34,
    "timestamp": "2025-01-14T10:30:15.123456",
    "status": "SUCCESS"
  },
  "api_response": {
    "id": "1",
    "solutions": {
      "combined": {
        "cost": 273.77,
        "vehiclesUsed": 4,
        "unassigned": 0,
        "routes": [...]
      },
      "sep1": {
        "cost": 171.38,
        "vehiclesUsed": 2,
        "unassigned": 0,
        "routes": [...]
      },
      "sep2": {
        "cost": 168.02,
        "vehiclesUsed": 2,
        "unassigned": 0,
        "routes": [...]
      }
    }
  }
}
```

### Relatório CSV
```
results/processing_report.csv
```

Contém:
- Nome da instância
- Status (SUCCESS/FAILED)
- Custos (combined, sep1, sep2)
- **Tempo de processamento (processing_time_seconds)**
- Timestamp
- Mensagens de erro (se houver)

**Exemplo:**
```csv
instance,status,cost_combined,cost_sep1,cost_sep2,processing_time_seconds,timestamp,error_message
vrps_1L,SUCCESS,1234.56,678.90,555.66,12.34,2025-01-14T10:30:15,
vrps_2L,SUCCESS,2345.67,890.12,1455.55,15.67,2025-01-14T10:30:30,
```

### Logs
```
results/logs/execution.log
```

Logs detalhados de toda a execução.

## 📝 Formato dos Dados

### Arquivo .dat (entrada)
```
Id=1;
c=2;
n=23;
N={1,2,3,...,23};
D={24,25};
Q=100;
CJ=[{2},{1,2},...];
d=[[0,10],[19,14],...];
m=[5,5];
K=[{1,2,3,4,5},{6,7,8,9,10}];
cv=50;
cost = #[
  <1,2>:36.50,
  <1,3>:57.08,
  ...
]#;
```

### JSON da API (saída)
```json
{
  "id": "1",
  "fleetSize": "FINITE",
  "capacityQ": 100,
  "vehicles": { "nv1": 5, "nv2": 5 },
  "depots": [
    { "id": "P24" },
    { "id": "P25" }
  ],
  "services": [
    {
      "id": "P1",
      "demandCommodity1": 0,
      "demandCommodity2": 10,
      "serviceTime": 0,
      "timeWindow": [0, 72000]
    },
    ...
  ],
  "costs": {
    "symmetric": true,
    "entries": [
      { "from": "P1", "to": "P2", "cost": 36.50 },
      ...
    ]
  },
  "algorithm": { "maxIterations": 2000, "threads": 1, "randomSeed": 42 },
  "output": { "returnCombined": true, "returnSep1": true, "returnSep2": true }
}
```

## ⚙️ Configuração

### Alterar URL da API

Edite `config.py`:
```python
API_BASE_URL = "http://localhost:8080"
```

Ou crie arquivo `.env`:
```
API_BASE_URL=http://meu-servidor:8080
```

### Alterar Timeout

Em `config.py`:
```python
API_TIMEOUT = 300  # 5 minutos em segundos
```

### Alterar Retry

Em `config.py`:
```python
MAX_RETRIES = 3
RETRY_DELAY = 2  # segundos entre tentativas
```

## ⏱️ Tempo de Processamento

O tempo de processamento é medido e salvo em **dois lugares**:

### 1. No JSON de cada resultado

```json
{
  "metadata": {
    "processing_time_seconds": 12.34,
    ...
  }
}
```

### 2. No CSV de relatório

```csv
instance,status,cost_combined,...,processing_time_seconds,...
vrps_1L,SUCCESS,1234.56,...,12.34,...
```

### Analisar Estatísticas de Tempo

Use o script de análise:

```bash
python analyze_results.py
```

Exibe:
- Tempo total de processamento
- Tempo médio, mínimo e máximo
- Instância mais rápida e mais lenta
- Estatísticas de custos

**Exemplo de saída:**
```
ESTATÍSTICAS DE TEMPO DE PROCESSAMENTO
Total:                156.78s
Média:                13.07s
Mínimo:               8.45s
Máximo:               25.34s

EXTREMOS
Mais rápida:          vrps_1L (8.45s)
Mais lenta:           vrps_8L (25.34s)
```

## 🔄 Continuar Processamento

Se o processamento for interrompido:

1. Execute novamente: `python orchestrator.py`
2. O orquestrador detecta automaticamente instâncias já processadas
3. Continua apenas com as restantes

## 🧹 Reprocessar Tudo

Para limpar resultados e reprocessar:

```bash
python clear_results.py
```

Confirme com "yes" e execute novamente:
```bash
python orchestrator.py
```

## 📈 Acompanhar Progresso

Durante a execução, você verá:

```
Processing instances: 45%|████▌     | 5/12 [00:32<00:39, 1.39instance/s, success=4, failed=1]
```

Mostra:
- Progresso: 5/12 (41.67%)
- Tempo decorrido: 32s
- Tempo estimado restante: 39s
- Taxa: 1.39 instâncias/segundo
- Sucesso: 4 instâncias
- Falha: 1 instância

## 🛠️ Solução de Problemas

### Custos não aparecem no CSV

Se os campos `cost_combined`, `cost_sep1`, `cost_sep2` estiverem vazios no CSV:

**1. Debug a resposta da API:**

```bash
python debug_api_response.py instances/vrps_1L.dat
```

Esse script irá:
- Enviar uma instância para a API
- Mostrar a estrutura completa da resposta
- Salvar em `debug_response_*.json`
- Indicar se `totalCost` foi encontrado

**2. Verificar logs:**

```bash
cat results/logs/execution.log | grep -i "cost"
```

Procure por avisos como:
- `Cost not found for combined`
- `Error extracting cost`

**3. Verificar estrutura da resposta:**

A API retorna no formato:
```json
{
  "solutions": {
    "combined": { "cost": 273.77, ... },
    "sep1": { "cost": 171.38, ... },
    "sep2": { "cost": 168.02, ... }
  }
}
```

O orquestrador extrai automaticamente:
- `response.solutions.combined.cost` ✓
- `response.solutions.sep1.cost` ✓
- `response.solutions.sep2.cost` ✓

E também suporta formatos alternativos como `totalCost` ou sem wrapper `solutions`.

**4. Se o problema persistir:**

Verifique manualmente um arquivo de resultado:

```bash
cat results/result_vrps_1L.json
```

Veja se `api_response` contém as soluções e custos.

### API não responde

```bash
python check_api.py
```

Se falhar, verifique:
- A API Spring Boot está rodando?
- A porta 8080 está correta?
- Firewall bloqueando?

### Erro de parse

```bash
python test_single_instance.py instances/vrps_PROBLEMA.dat
```

Verifique nos logs:
```bash
cat results/logs/execution.log
```

### Timeout

Aumente em `config.py`:
```python
API_TIMEOUT = 600  # 10 minutos
```

## 📞 Comandos Úteis

```bash
# Verificar API
python check_api.py

# Testar uma instância
python test_single_instance.py instances/vrps_1L.dat

# Ver instâncias
ls instances/

# Processar todas
python orchestrator.py

# Analisar resultados (tempos e custos)
python analyze_results.py

# Ver relatório CSV
cat results/processing_report.csv

# Ver logs
cat results/logs/execution.log

# Limpar resultados
python clear_results.py
```

## 📦 Estrutura Final

```
SCCVRP-API/
├── instances/              # 12 arquivos .dat
│   ├── vrps_1L.dat
│   ├── vrps_2L.dat
│   └── ...
├── results/               # Resultados
│   ├── result_vrps_1L.json
│   ├── result_vrps_2L.json
│   ├── processing_report.csv
│   └── logs/
│       └── execution.log
├── config.py              # Configurações
├── parser.py              # Parser OPL
├── mapper.py              # Mapeamento
├── orchestrator.py        # Orquestrador ⭐
├── requirements.txt       # Dependências
└── *.py                   # Scripts auxiliares
```

## 🎯 Próximos Passos

1. ✅ Instalar dependências: `pip install -r requirements.txt`
2. ✅ Verificar API: `python check_api.py`
3. ✅ Testar uma instância: `python test_single_instance.py instances/vrps_1L.dat`
4. 🚀 **Processar todas**: `python orchestrator.py`
5. 📊 Analisar relatório: `results/processing_report.csv`

---

**Dica**: Use `run_orchestrator.bat` (Windows) para execução guiada com verificações automáticas!
