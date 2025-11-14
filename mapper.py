"""
Mapper para converter dados .dat parseados para JSON da API
"""
import logging
from typing import Dict, Any, List
from pathlib import Path
import config

logger = logging.getLogger(__name__)


class VRPMapper:
    """Mapeia dados parseados do .dat para formato JSON da API"""

    def __init__(self, parsed_data: Dict[str, Any], instance_name: str):
        self.data = parsed_data
        self.instance_name = instance_name

    def map_to_api_json(self) -> Dict[str, Any]:
        """
        Converte dados parseados para formato JSON da API

        Returns:
            Dict no formato esperado pela API
        """
        logger.info(f"Mapping instance: {self.instance_name}")

        try:
            # Usar o Id do arquivo .dat, convertido para string
            instance_id = str(self.data['Id'])

            api_json = {
                "id": instance_id,
                "fleetSize": config.FLEET_SIZE,
                "capacityQ": self.data['Q'],
                "vehicles": self._map_vehicles(),
                "depots": self._map_depots(),
                "services": self._map_services(),
                "costs": self._map_costs(),
                "algorithm": config.ALGORITHM_CONFIG.copy(),
                "output": config.OUTPUT_CONFIG.copy()
            }

            logger.info(f"Successfully mapped {self.instance_name} (ID: {instance_id})")
            return api_json

        except Exception as e:
            logger.error(f"Error mapping {self.instance_name}: {str(e)}")
            raise

    def _map_vehicles(self) -> Dict[str, int]:
        """
        Mapeia veículos: m = [5, 5] → {"nv1": 5, "nv2": 5}

        Returns:
            Dict com veículos por depósito
        """
        vehicles = {}
        m_values = self.data['m']

        for idx, count in enumerate(m_values, start=1):
            vehicle_key = f"nv{idx}"
            vehicles[vehicle_key] = count

        logger.debug(f"Mapped vehicles: {vehicles}")
        return vehicles

    def _map_depots(self) -> List[Dict[str, str]]:
        """
        Mapeia depósitos: D = {11, 12} → [{"id": "P11"}, {"id": "P12"}]

        Usa o ID do depósito diretamente (11 -> P11, 12 -> P12)

        Returns:
            Lista de depósitos
        """
        depots = []
        depot_ids = sorted(self.data['D'])  # Ordenar para consistência

        for depot_id in depot_ids:
            # Usar o ID do depósito diretamente
            depot_key = f"P{depot_id}"
            depots.append({"id": depot_key})

        logger.debug(f"Mapped depots: {depots}")
        return depots

    def _map_services(self) -> List[Dict[str, Any]]:
        """
        Mapeia serviços (clientes):
        Para cada cliente em N, cria um service com demandas

        Returns:
            Lista de serviços
        """
        services = []
        clients = sorted(self.data['N'])  # Ordenar para consistência
        demands = self.data['d']
        c = self.data['c']  # número de commodities

        for client in clients:
            # Índice no array de demandas (0-based)
            demand_idx = client - 1

            # Criar service com ordem específica dos campos
            service = {"id": f"P{client}"}

            # Adicionar demandas para cada commodity
            if demand_idx < len(demands):
                client_demands = demands[demand_idx]

                # Adicionar demanda para cada commodity
                for commodity_idx in range(c):
                    demand_key = f"demandCommodity{commodity_idx + 1}"
                    if commodity_idx < len(client_demands):
                        service[demand_key] = client_demands[commodity_idx]
                    else:
                        service[demand_key] = 0
            else:
                # Se não houver demandas para este cliente, preencher com 0
                for commodity_idx in range(c):
                    demand_key = f"demandCommodity{commodity_idx + 1}"
                    service[demand_key] = 0

            # Adicionar serviceTime e timeWindow por último
            service["serviceTime"] = config.SERVICE_TIME
            service["timeWindow"] = config.TIME_WINDOW.copy()

            services.append(service)

        logger.debug(f"Mapped {len(services)} services")
        return services

    def _map_costs(self) -> Dict[str, Any]:
        """
        Mapeia matriz de custos:
        cost = #[<1,2>:10.5] → {"symmetric": true, "entries": [...]}

        Returns:
            Dict com custos
        """
        cost_entries = []
        cost_matrix = self.data['cost']

        for from_node, to_node, cost in cost_matrix:
            entry = {
                "from": f"P{from_node}",
                "to": f"P{to_node}",
                "cost": cost
            }
            cost_entries.append(entry)

        costs = {
            "symmetric": True,  # Assumindo matriz simétrica
            "entries": cost_entries
        }

        logger.debug(f"Mapped {len(cost_entries)} cost entries")
        return costs


def map_dat_to_api(parsed_data: Dict[str, Any], instance_name: str) -> Dict[str, Any]:
    """
    Função auxiliar para mapear dados parseados para JSON da API

    Args:
        parsed_data: Dados parseados do arquivo .dat
        instance_name: Nome da instância (sem extensão)

    Returns:
        Dict no formato JSON da API
    """
    mapper = VRPMapper(parsed_data, instance_name)
    return mapper.map_to_api_json()
