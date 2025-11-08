package br.ime.sccvrp_api.domain.dto;

import java.util.List;

public record VrpRequest(
        String id,
        String fleetSize,     // "FINITE" ou "INFINITE"
        int capacityQ,
        VehiclesDTO vehicles,
        List<DepotDTO> depots,      // depots.get(0) == depósito 1 ; depots.get(1) == depósito 2
        List<ServiceDTO> services,
        CostsDTO costs,
        AlgorithmDTO algorithm,
        OutputFlags output
) {}
