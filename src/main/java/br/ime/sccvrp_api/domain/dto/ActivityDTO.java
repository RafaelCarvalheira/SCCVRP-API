package br.ime.sccvrp_api.domain.dto;

public record ActivityDTO(
        String activity,    // start | service | end
        String node,        // id do Location (ex.: P25)
        String job,         // id do job (ex.: 2P3), null para start/end
        Double arrTime,     // null no start
        Double endTime,     // null no end
        Double costAcc      // custo acumulado até aqui
) {}
