package br.ime.sccvrp_api.domain.dto;

import java.util.List;

public record RouteDTO(String vehicleId, List<ActivityDTO> sequence) {}
