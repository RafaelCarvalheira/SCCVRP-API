package br.ime.sccvrp_api.domain.dto;

import java.util.List;

public record ServiceDTO(
        String id,
        int demandCommodity1,
        int demandCommodity2,
        Integer serviceTime,
        List<Integer> timeWindow, // [start, end]
        Double x,
        Double y
) {}