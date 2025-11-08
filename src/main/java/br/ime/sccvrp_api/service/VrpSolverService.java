package br.ime.sccvrp_api.service;

import br.ime.sccvrp_api.domain.dto.*;
import br.ime.sccvrp_api.mapper.SolutionMapper;

import com.graphhopper.jsprit.core.algorithm.VehicleRoutingAlgorithm;
import com.graphhopper.jsprit.core.algorithm.box.Jsprit;
import com.graphhopper.jsprit.core.problem.Location;
import com.graphhopper.jsprit.core.problem.VehicleRoutingProblem;
import com.graphhopper.jsprit.core.problem.job.Service; // jsprit
import com.graphhopper.jsprit.core.problem.solution.VehicleRoutingProblemSolution;
import com.graphhopper.jsprit.core.problem.solution.route.activity.TimeWindow;
import com.graphhopper.jsprit.core.problem.vehicle.VehicleImpl;
import com.graphhopper.jsprit.core.problem.vehicle.VehicleTypeImpl;
import com.graphhopper.jsprit.core.util.Coordinate;
import com.graphhopper.jsprit.core.util.Solutions;
import com.graphhopper.jsprit.core.util.VehicleRoutingTransportCostsMatrix;
import com.graphhopper.jsprit.core.util.RandomNumberGeneration;
import java.util.Random;

import java.util.*;

@org.springframework.stereotype.Service
public class VrpSolverService {

    public VrpSolutionResponse solve(VrpRequest req) {
        Objects.requireNonNull(req, "request nulo");

        VehicleRoutingProblem.Builder vrpCombined = VehicleRoutingProblem.Builder.newInstance();
        VehicleRoutingProblem.Builder vrpSep1     = VehicleRoutingProblem.Builder.newInstance();
        VehicleRoutingProblem.Builder vrpSep2     = VehicleRoutingProblem.Builder.newInstance();

        int Q = req.capacityQ();

        // Tipos (iguais ao seu código)
        var type1 = VehicleTypeImpl.Builder.newInstance("1_type")
                .addCapacityDimension(0, Q).addCapacityDimension(1, 0)
                .setCostPerDistance(1.0).build();
        var type2 = VehicleTypeImpl.Builder.newInstance("2_type")
                .addCapacityDimension(0, 0).addCapacityDimension(1, Q)
                .setCostPerDistance(1.0).build();
        var type3 = VehicleTypeImpl.Builder.newInstance("3_type")
                .addCapacityDimension(2, Q)
                .setCostPerDistance(1.0).build();

        // Locations
        Map<String, Location> locs = new LinkedHashMap<>();

        // Depósitos (assumimos 2: depósito 1 e 2)
        if (req.depots() == null || req.depots().size() < 2) {
            throw new IllegalArgumentException("Forneça ao menos 2 depósitos em 'depots'.");
        }
        Location depot1 = toLocation(req.depots().get(0));
        Location depot2 = toLocation(req.depots().get(1));
        locs.put(depot1.getId(), depot1);
        locs.put(depot2.getId(), depot2);

        // Veículos
        addVehicles(vrpCombined, req.vehicles().nv1(), "1_", depot1, type3, "driver1");
        addVehicles(vrpCombined, req.vehicles().nv2(), "2_", depot2, type3, "driver2");

        addVehicles(vrpSep1,     req.vehicles().nv1(), "Sep1_", depot1, type1, null);
        addVehicles(vrpSep2,     req.vehicles().nv2(), "Sep2_", depot2, type2, null);

        // Services
        int idx = 1;
        for (ServiceDTO s : req.services()) {
            Location l = toLocation(s, idx);
            locs.put(l.getId(), l);

            int d1 = s.demandCommodity1();
            int d2 = s.demandCommodity2();
            int svcTime = s.serviceTime() != null ? s.serviceTime() : 0;
            List<Integer> tw = (s.timeWindow() != null && s.timeWindow().size() == 2)
                    ? s.timeWindow() : List.of(0, 72000);

            if (d1 == 0 && d2 > 0) {
                vrpCombined.addJob(Service.Builder.newInstance(s.id())
                        .setServiceTime(svcTime)
                        .addSizeDimension(2, d2)
                        .setTimeWindow(TimeWindow.newInstance(tw.get(0), tw.get(1)))
                        .setLocation(l)
                        .addRequiredSkill("driver2")
                        .build());
            } else if (d2 == 0 && d1 > 0) {
                vrpCombined.addJob(Service.Builder.newInstance(s.id())
                        .setServiceTime(svcTime)
                        .addSizeDimension(2, d1)
                        .setTimeWindow(TimeWindow.newInstance(tw.get(0), tw.get(1)))
                        .setLocation(l)
                        .addRequiredSkill("driver1")
                        .build());
            } else if (d1 > 0 && d2 > 0) {
                String suffix = s.id().startsWith("P") ? s.id().substring(1) : s.id();
                vrpCombined.addJob(Service.Builder.newInstance("P(1)" + suffix)
                        .setServiceTime(svcTime)
                        .addSizeDimension(2, d1)
                        .setTimeWindow(TimeWindow.newInstance(tw.get(0), tw.get(1)))
                        .setLocation(l)
                        .build());
                vrpCombined.addJob(Service.Builder.newInstance("P(2)" + suffix)
                        .setServiceTime(svcTime)
                        .addSizeDimension(2, d2)
                        .setTimeWindow(TimeWindow.newInstance(tw.get(0), tw.get(1)))
                        .setLocation(l)
                        .build());
            }

            if (d1 > 0) {
                vrpSep1.addJob(Service.Builder.newInstance("1" + s.id())
                        .setServiceTime(svcTime)
                        .addSizeDimension(0, d1)
                        .addSizeDimension(1, 0)
                        .setTimeWindow(TimeWindow.newInstance(tw.get(0), tw.get(1)))
                        .setLocation(l)
                        .build());
            }
            if (d2 > 0) {
                vrpSep2.addJob(Service.Builder.newInstance("2" + s.id())
                        .setServiceTime(svcTime)
                        .addSizeDimension(0, 0)
                        .addSizeDimension(1, d2)
                        .setTimeWindow(TimeWindow.newInstance(tw.get(0), tw.get(1)))
                        .setLocation(l)
                        .build());
            }
            idx++;
        }

        // Matriz de custos (tempo = distância = custo)
        VehicleRoutingTransportCostsMatrix m = buildMatrix(req, locs);
        vrpCombined.setRoutingCost(m);
        vrpSep1.setRoutingCost(m);
        vrpSep2.setRoutingCost(m);

        // Fleet size
        VehicleRoutingProblem.FleetSize fs = VehicleRoutingProblem.FleetSize.FINITE;
        if (req.fleetSize() != null) {
            fs = VehicleRoutingProblem.FleetSize.valueOf(req.fleetSize());
        }
        vrpCombined.setFleetSize(fs);
        vrpSep1.setFleetSize(fs);
        vrpSep2.setFleetSize(fs);

        // Resolve
        VrpSolutionResponse out = new VrpSolutionResponse(req.id());

        if (req.output() == null || Boolean.TRUE.equals(req.output().returnCombined())) {
            out.put("combined", run(vrpCombined, req.algorithm()));
        }
        if (req.output() != null && Boolean.TRUE.equals(req.output().returnSep1())) {
            out.put("sep1", run(vrpSep1, req.algorithm()));
        }
        if (req.output() != null && Boolean.TRUE.equals(req.output().returnSep2())) {
            out.put("sep2", run(vrpSep2, req.algorithm()));
        }

        return out;
    }

    private static Location toLocation(DepotDTO d) {
        double x = d.x() != null ? d.x() : 0.0;
        double y = d.y() != null ? d.y() : 0.0;
        return Location.Builder.newInstance().setId(d.id()).setCoordinate(new Coordinate(x, y)).build();
    }

    private static Location toLocation(ServiceDTO s, int idx) {
        double x = s.x() != null ? s.x() : idx;
        double y = s.y() != null ? s.y() : idx;
        return Location.Builder.newInstance().setId(s.id()).setCoordinate(new Coordinate(x, y)).build();
    }

    private static void addVehicles(VehicleRoutingProblem.Builder b, int n, String prefix,
                                    Location start, VehicleTypeImpl type, String skill) {
        for (int i = 1; i <= n; i++) {
            VehicleImpl.Builder vb = VehicleImpl.Builder.newInstance(prefix + i + "_vehicle")
                    .setStartLocation(start)
                    .setType(type);
            if (skill != null) vb.addSkill(skill);
            b.addVehicle(vb.build());
        }
    }

    private static VehicleRoutingTransportCostsMatrix buildMatrix(VrpRequest req, Map<String, Location> locs) {
        var mb = VehicleRoutingTransportCostsMatrix.Builder.newInstance(req.costs().symmetric());

        // zera diagonal de todos os nós conhecidos
        for (String id : locs.keySet()) {
            mb.addTransportTime(id, id, 0);
            mb.addTransportDistance(id, id, 0);
        }

        for (CostEntry e : req.costs().entries()) {
            mb.addTransportTime(e.from(), e.to(), e.cost());
            mb.addTransportDistance(e.from(), e.to(), e.cost());
            if (req.costs().symmetric()) {
                mb.addTransportTime(e.to(), e.from(), e.cost());
                mb.addTransportDistance(e.to(), e.from(), e.cost());
            }
        }
        return mb.build();
    }

    private static NamedSolution run(VehicleRoutingProblem.Builder builder, AlgorithmDTO alg) {
        VehicleRoutingProblem vrp = builder.build();

        // Seed determinística (jsprit 1.8 não tem Jsprit.Parameter.RANDOM)
//        if (alg != null && alg.randomSeed() != null) {
//            RandomNumberGeneration.reset(alg.randomSeed());
//        }
        if (alg != null && alg.randomSeed() != null) {
            RandomNumberGeneration.reset(new Random(alg.randomSeed().longValue()));
        }

        int threads = (alg != null && alg.threads() > 0) ? alg.threads() : 1;

        VehicleRoutingAlgorithm vra = Jsprit.Builder.newInstance(vrp)
                .setProperty(Jsprit.Parameter.THREADS, String.valueOf(threads))
                .buildAlgorithm();

        if (alg != null && alg.maxIterations() > 0) {
            vra.setMaxIterations(alg.maxIterations());
        }

        Collection<VehicleRoutingProblemSolution> sols = vra.searchSolutions();
        return SolutionMapper.toDto(vrp, Solutions.bestOf(sols));
    }
}
