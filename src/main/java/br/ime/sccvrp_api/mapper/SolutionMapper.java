package br.ime.sccvrp_api.mapper;

import br.ime.sccvrp_api.domain.dto.ActivityDTO;
import br.ime.sccvrp_api.domain.dto.NamedSolution;
import br.ime.sccvrp_api.domain.dto.RouteDTO;
import com.graphhopper.jsprit.core.problem.Location;
import com.graphhopper.jsprit.core.problem.VehicleRoutingProblem;
import com.graphhopper.jsprit.core.problem.job.Job;
import com.graphhopper.jsprit.core.problem.solution.VehicleRoutingProblemSolution;
import com.graphhopper.jsprit.core.problem.solution.route.VehicleRoute;
import com.graphhopper.jsprit.core.problem.solution.route.activity.*;
import com.graphhopper.jsprit.core.problem.solution.route.activity.TourActivity;
import com.graphhopper.jsprit.core.problem.solution.route.activity.TourActivity.JobActivity;

import java.util.ArrayList;
import java.util.List;

public final class SolutionMapper {

    private SolutionMapper() {}

    public static NamedSolution toDto(VehicleRoutingProblem vrp, VehicleRoutingProblemSolution sol) {
        List<RouteDTO> routes = new ArrayList<>();
        for (VehicleRoute r : sol.getRoutes()) {
            routes.add(mapRoute(vrp, r));
        }
        return new NamedSolution(sol.getCost(), sol.getRoutes().size(), sol.getUnassignedJobs().size(), routes);
    }

    private static RouteDTO mapRoute(VehicleRoutingProblem vrp, VehicleRoute r) {
        List<ActivityDTO> seq = new ArrayList<>();

        Start start = r.getStart();
        End end = r.getEnd();
        var costs = vrp.getTransportCosts();

        double costAcc = 0d;

        // START
        seq.add(new ActivityDTO(
                "start",
                idOf(start.getLocation()),
                null,
                null,
                start.getEndTime(),
                costAcc
        ));

        // caminhamos pelas activities
        Location prevLoc = start.getLocation();
        double departTime = start.getEndTime();

        for (TourActivity a : r.getActivities()) {
            Location here = a.getLocation();
            // custo entre prev -> here
            double stepCost = costs.getTransportCost(prevLoc, here, departTime, r.getDriver(), r.getVehicle());
            costAcc += stepCost;

//            String jobId = null;
//            if (a instanceof JobActivity ja) {
//                Job j = ja.getJob();
//                if (j != null) jobId = j.getId();
//            }
            String jobId = null;
            if (a instanceof TourActivity.JobActivity) {
                Job j = ((TourActivity.JobActivity) a).getJob();
                if (j != null) jobId = j.getId();
            }

            seq.add(new ActivityDTO(
                    "service",
                    idOf(here),
                    jobId,
                    d(a.getArrTime()),
                    d(a.getEndTime()),
                    costAcc
            ));

            prevLoc = here;
            departTime = a.getEndTime();
        }

        // END
        if (end != null) {
            double stepCost = costs.getTransportCost(prevLoc, end.getLocation(), departTime, r.getDriver(), r.getVehicle());
            costAcc += stepCost;

            seq.add(new ActivityDTO(
                    "end",
                    idOf(end.getLocation()),
                    null,
                    d(end.getArrTime()),
                    null,
                    costAcc
            ));
        }

        return new RouteDTO(r.getVehicle().getId(), seq);
    }

    private static Double d(double v) {
        return Double.isNaN(v) ? null : v;
    }

    private static String idOf(Location l) {
        return l == null ? null : l.getId();
    }
}
