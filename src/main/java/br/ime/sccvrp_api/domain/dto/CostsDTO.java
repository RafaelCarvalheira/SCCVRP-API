package br.ime.sccvrp_api.domain.dto;

import java.util.List;

public record CostsDTO(boolean symmetric, List<CostEntry> entries) {}
