from experta import *

from engine.facts import (
    RobotState,
    WarehousePos,
    Pavilion
)


class HeuristicRules:
    """
    Heuristic calculation rules. Computes h and f for 'open' states,
    then transitions them so SearchRules can pick the best.

    Three cases:
      1. Goal state: all remaining_needs empty + robot empty → h = 0
      2. Robot empty: h = Manhattan distance to warehouse
      3. Robot carries bouquets: h = Manhattan to nearest pavilion
         that still needs one of the carried bouquets
    """

    def _all_needs_empty(self, remaining_needs):
        """Check if every pavilion has no remaining needs."""
        for pid, needs in remaining_needs.items():
            if len(needs) > 0:
                return False
        return True

    def _manhattan(self, x1, y1, x2, y2):
        return abs(x1 - x2) + abs(y1 - y2)

    # -------------------------------------------------
    # Case 1: Goal state — h = 0
    # -------------------------------------------------
    @Rule(
        AS.state << RobotState(
            node_id=MATCH.node_id,
            x=MATCH.x,
            y=MATCH.y,
            bouquets=MATCH.bouquets,
            remaining_needs=MATCH.remaining_needs,
            trip_visited=MATCH.trip_visited,
            g=MATCH.g,
            path=MATCH.path,
            status="open"
        ),

        TEST(lambda bouquets: len(bouquets) == 0),
        TEST(lambda remaining_needs:
            all(len(v) == 0 for v in remaining_needs.values())
        ),

        salience=5000
    )
    def heuristic_goal_state(
        self, state,
        node_id, x, y,
        bouquets, remaining_needs, trip_visited,
        g, path
    ):
        self.retract(state)
        self.declare(
            RobotState(
                node_id=node_id,
                x=x, y=y,
                bouquets=list(bouquets),
                remaining_needs=remaining_needs,
                trip_visited=list(trip_visited),
                g=g,
                h=0.0,
                f=float(g),
                path=list(path),
                status="evaluated"
            )
        )

    # -------------------------------------------------
    # Case 2: Robot empty, needs remain → h = dist to warehouse
    # -------------------------------------------------
    @Rule(
        AS.state << RobotState(
            node_id=MATCH.node_id,
            x=MATCH.x,
            y=MATCH.y,
            bouquets=MATCH.bouquets,
            remaining_needs=MATCH.remaining_needs,
            trip_visited=MATCH.trip_visited,
            g=MATCH.g,
            path=MATCH.path,
            status="open"
        ),

        WarehousePos(x=MATCH.wx, y=MATCH.wy),

        TEST(lambda bouquets: len(bouquets) == 0),
        TEST(lambda remaining_needs:
            any(len(v) > 0 for v in remaining_needs.values())
        ),

        salience=5000
    )
    def heuristic_empty_robot(
        self, state,
        node_id, x, y,
        bouquets, remaining_needs, trip_visited,
        g, path,
        wx, wy
    ):
        h = float(self._manhattan(x, y, wx, wy))
        self.retract(state)
        self.declare(
            RobotState(
                node_id=node_id,
                x=x, y=y,
                bouquets=list(bouquets),
                remaining_needs=remaining_needs,
                trip_visited=list(trip_visited),
                g=g,
                h=h,
                f=float(g) + h,
                path=list(path),
                status="evaluated"
            )
        )

    # -------------------------------------------------
    # Case 3: Robot carries bouquets → h = nearest matching pavilion
    # -------------------------------------------------
    @Rule(
        AS.state << RobotState(
            node_id=MATCH.node_id,
            x=MATCH.x,
            y=MATCH.y,
            bouquets=MATCH.bouquets,
            remaining_needs=MATCH.remaining_needs,
            trip_visited=MATCH.trip_visited,
            g=MATCH.g,
            path=MATCH.path,
            status="open"
        ),

        TEST(lambda bouquets: len(bouquets) > 0),

        salience=5000
    )
    def heuristic_carrying_bouquets(
        self, state,
        node_id, x, y,
        bouquets, remaining_needs, trip_visited,
        g, path
    ):
        # Find nearest pavilion that needs one of the carried bouquets
        min_dist = float("inf")

        for pid, needs in remaining_needs.items():
            if len(needs) == 0:
                continue
            # Check if any carried bouquet matches this pavilion
            for b in bouquets:
                if b["color"] in needs and needs[b["color"]] > 0:
                    # Need to get pavilion coords — look up via engine facts
                    for fact in self.facts.values():
                        if (hasattr(fact, '__class__')
                            and fact.__class__.__name__ == 'Pavilion'
                            and hasattr(fact, 'id')
                            and fact["id"] == pid):
                            d = self._manhattan(x, y, fact["x"], fact["y"])
                            min_dist = min(min_dist, d)
                    break

        h = float(min_dist) if min_dist != float("inf") else 0.0

        self.retract(state)
        self.declare(
            RobotState(
                node_id=node_id,
                x=x, y=y,
                bouquets=list(bouquets),
                remaining_needs=remaining_needs,
                trip_visited=list(trip_visited),
                g=g,
                h=h,
                f=float(g) + h,
                path=list(path),
                status="evaluated"
            )
        )