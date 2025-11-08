package br.ime.sccvrp_api.domain.dto;

import java.util.HashMap;
import java.util.Map;

public class VrpSolutionResponse {
    private final String id;
    private final Map<String, NamedSolution> solutions = new HashMap<>();

    public VrpSolutionResponse(String id) { this.id = id; }

    public String getId() { return id; }
    public Map<String, NamedSolution> getSolutions() { return solutions; }

    public void put(String key, NamedSolution value) { solutions.put(key, value); }
}
