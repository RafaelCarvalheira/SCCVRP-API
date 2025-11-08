package br.ime.sccvrp_api.domain.dto;

import java.util.List;

public record NamedSolution(
        double cost,
        int vehiclesUsed,
        int unassigned,
        List<RouteDTO> routes
) {}
