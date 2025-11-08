package br.ime.sccvrp_api.controller;

import br.ime.sccvrp_api.domain.dto.VrpRequest;
import br.ime.sccvrp_api.domain.dto.VrpSolutionResponse;
import br.ime.sccvrp_api.service.VrpSolverService;
import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api")
public class VrpController {

    private final VrpSolverService solver;

    public VrpController(VrpSolverService solver) {
        this.solver = solver;
    }

    @PostMapping("/solve")
    public ResponseEntity<VrpSolutionResponse> solve(@Valid @RequestBody VrpRequest req) {
        return ResponseEntity.ok(solver.solve(req));
    }
}
