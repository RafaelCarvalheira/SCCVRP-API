# VRP Orchestrator

Orquestrador Python para processar instâncias de Vehicle Routing Problem (VRP) em lote.

## Visão Geral

Este projeto processa automaticamente 100+ instâncias de VRP armazenadas em arquivos `.dat` (formato OPL/IBM CPLEX), converte-as para JSON e envia para uma API Spring Boot que retorna soluções otimizadas de roteamento.

## Características

- **Parser Robusto**: Parse completo de arquivos `.dat` no formato OPL
- **Mapeamento Automático**: Conversão automática de dados .dat para JSON da API
- **Processamento em Lote**: Processa múltiplas instâncias sequencialmente
- **Progress Bar**: Visualização em tempo real do progresso
- **Retry Logic**: Até 3 tentativas automáticas em caso de falha
- **Timeout**: Limite de 5 minutos por instância
- **Continuação**: Detecta e pula instâncias já processadas
- **Logging Detalhado**: Logs em arquivo e console
- **Relatório CSV**: Resumo completo com custos e status

## Estrutura do Projeto

```
SCCVRP-API/
├── instances/              # Arquivos .dat de entrada
│   ├── instance_001.dat
│   ├── instance_002.dat
│   └── ...
├── results/               # Resultados JSON da API
│   ├── result_instance_001.json
│   ├── result_instance_002.json
│   ├── logs/
│   │   └── execution.log
│   └── processing_report.csv
├── config.py              # Configurações
├── parser.py              # Parser de arquivos .dat
├── mapper.py              # Mapeamento .dat → JSON
├── orchestrator.py        # Orquestrador principal
├── requirements.txt       # Dependências
└── README.md             # Este arquivo
```

## Instalação

### 1. Pré-requisitos

- Python 3.8+
- API Spring Boot rodando em `http://localhost:8080`

### 2. Instalar Dependências

```bash
pip install -r requirements.txt
```

## Uso

### 1. Preparar Instâncias

Coloque todos os arquivos `.dat` na pasta `instances/`:

**Formatos aceitos:**
- `vrps_1L.dat`, `vrps_2L.dat` (com "L")
- `vrps_8001.dat`, `vrps_8002.dat` (sem "L")
- Qualquer nome terminando em `.dat`

```bash
# Exemplo de estrutura de arquivo .dat
Id = 1;
c = 2;
n = 23;
Q = 100;
N = {1,2,3,4,5};
D = {24,25};
m = [5,5];
CJ = [{2},{1,2},{1}];
d = [[10,20], [15,25], [8,12]];
cost = #[<1,2>:36.5, <1,3>:42.0, ...]#;
```

### 2. Iniciar API

Certifique-se de que a API Spring Boot está rodando:

```bash
# Verificar se a API está acessível
curl http://localhost:8080/api/solve
```

### 3. Executar Orquestrador

```bash
python orchestrator.py
```

### 4. Acompanhar Progresso

O orquestrador exibirá:
- Progress bar com X/100 instâncias
- Logs em tempo real
- Contadores de sucesso/falha

```
Processing instances: 45%|████▌     | 45/100 [00:32<00:39, 1.39instance/s, success=43, failed=2]
```

## Configuração

Edite `config.py` para personalizar:

```python
# URL da API
API_BASE_URL = "http://localhost:8080"

# Timeout (segundos)
API_TIMEOUT = 300  # 5 minutos

# Retry
MAX_RETRIES = 3
RETRY_DELAY = 2  # segundos

# Algoritmo
ALGORITHM_CONFIG = {
    "maxIterations": 2000,
    "threads": 1,
    "randomSeed": 42
}
```

### Variáveis de Ambiente

Você também pode configurar via variável de ambiente:

```bash
# Linux/Mac
export API_BASE_URL=http://meu-servidor:8080

# Windows
set API_BASE_URL=http://meu-servidor:8080
```

## Formato dos Dados

### Arquivo .dat (Entrada)

```opl
Id = 1;
c = 2;                          // Número de commodities
n = 5;                          // Número de clientes
Q = 100;                        // Capacidade dos veículos
N = {1,2,3,4,5};               // Conjunto de clientes
D = {24,25};                    // Conjunto de depósitos
m = [5,5];                      // Veículos por depósito
CJ = #[1:{2}, 2:{1,2}];        // Commodities por cliente
d = [[10,20], [15,25]];        // Demandas [commodity1, commodity2]
cost = #[<1,2>:36.5, <1,3>:42.0]; // Matriz de custos
```

### JSON da API (Saída)

```json
{
  "id": "instance_001",
  "fleetSize": "FINITE",
  "capacityQ": 100,
  "vehicles": {"nv1": 5, "nv2": 5},
  "depots": [{"id": "P11"}, {"id": "P12"}],
  "services": [
    {
      "id": "P1",
      "demandCommodity1": 10,
      "demandCommodity2": 20,
      "serviceTime": 0,
      "timeWindow": [0, 72000]
    }
  ],
  "costs": {
    "symmetric": true,
    "entries": [
      {"from": "P1", "to": "P2", "cost": 36.5}
    ]
  },
  "algorithm": {
    "maxIterations": 2000,
    "threads": 1,
    "randomSeed": 42
  },
  "output": {
    "returnCombined": true,
    "returnSep1": true,
    "returnSep2": true
  }
}
```

## Relatório e Resultados

### JSON de Resultados

Cada instância processada gera um arquivo `result_*.json` com a seguinte estrutura:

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

O arquivo `results/processing_report.csv` contém:

| Campo | Descrição |
|-------|-----------|
| instance | Nome da instância |
| status | SUCCESS ou FAILED |
| cost_combined | Custo da solução combinada |
| cost_sep1 | Custo da solução separada 1 |
| cost_sep2 | Custo da solução separada 2 |
| processing_time_seconds | Tempo de processamento |
| timestamp | Data/hora do processamento |
| error_message | Mensagem de erro (se houver) |

## Logs

Os logs são salvos em `results/logs/execution.log` e incluem:

- Início/fim de processamento de cada instância
- Tentativas de retry
- Erros detalhados
- Estatísticas finais

Exemplo:

```
2025-01-14 10:30:15 - orchestrator - INFO - Processing instance_001...
2025-01-14 10:30:18 - parser - INFO - Successfully parsed instance_001.dat
2025-01-14 10:30:18 - mapper - INFO - Successfully mapped instance_001
2025-01-14 10:30:22 - orchestrator - INFO - Successfully processed instance_001 in 7.23s
```

## Tratamento de Erros

O orquestrador implementa tratamento robusto de erros:

### Retry Logic
- Até 3 tentativas para cada instância
- Delay de 2s entre tentativas
- Continua processando mesmo com falhas

### Timeout
- 5 minutos por instância
- Previne travamento em instâncias problemáticas

### Continuação
- Detecta resultados existentes
- Pula instâncias já processadas
- Permite retomar execução interrompida

## Módulos

### `parser.py`

Responsável por fazer parse dos arquivos `.dat`:

```python
from parser import parse_dat_file

data = parse_dat_file(Path("instances/instance_001.dat"))
print(data['N'])  # {1, 2, 3, 4, 5}
```

### `mapper.py`

Converte dados parseados para JSON da API:

```python
from mapper import map_dat_to_api

api_json = map_dat_to_api(parsed_data, "instance_001")
```

### `orchestrator.py`

Orquestra todo o processamento:

```python
from orchestrator import VRPOrchestrator

orchestrator = VRPOrchestrator()
orchestrator.run()
```

## Solução de Problemas

### API não está acessível

```
Error: Connection refused
```

**Solução**: Verifique se a API Spring Boot está rodando:

```bash
curl http://localhost:8080/api/solve
```

### Timeout frequente

```
Error: API request timed out
```

**Solução**: Aumente o timeout em `config.py`:

```python
API_TIMEOUT = 600  # 10 minutos
```

### Erro de parse

```
Error parsing instance_001.dat: Variable N not found
```

**Solução**: Verifique se o arquivo `.dat` está no formato correto OPL.

### Sem instâncias para processar

```
No instances to process!
```

**Solução**:
- Verifique se há arquivos `.dat` em `instances/`
- Ou todas as instâncias já foram processadas (verifique `results/`)

## Desenvolvimento

### Adicionar Novos Campos

Para adicionar novos campos ao mapeamento, edite `mapper.py`:

```python
def _map_services(self):
    # ...
    service = {
        "id": f"P{client}",
        "newField": self.data['new_field'],  # Adicionar aqui
        # ...
    }
```

### Customizar Parser

Para suportar novos formatos de variáveis, edite `parser.py`:

```python
def parse(self):
    # ...
    self.data['new_var'] = self._parse_custom('new_var')
```

## Licença

Este projeto é parte do SCCVRP-API.

## Contato

Para questões ou sugestões, entre em contato com a equipe de desenvolvimento.
