from experta import *

from engine.facts import (
    RobotState,
    Pavilion,
    NodeCounter,
    GeneratedAction
)


class UnloadRules:
    """
    Unloading rules: robot unloads matching bouquets at a pavilion.

    unload_at_pavilion:
      - Robot must be at the pavilion's cell
      - Robot must carry bouquets matching the pavilion's flower_type
      - Only unloads colors that are still needed (remaining_needs > 0)
      - Updates remaining_needs in the child state
      - Cost: g + 1
    """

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
            status="active"
        ),

        Pavilion(
            id=MATCH.pavilion_id,
            flower_type=MATCH.flower_type,
            x=MATCH.x,
            y=MATCH.y
        ),

        AS.counter << NodeCounter(value=MATCH.child_id),

        # Robot carries at least one bouquet matching this pavilion
        TEST(
            lambda bouquets, flower_type, remaining_needs, pavilion_id:
            pavilion_id in remaining_needs
            and any(
                b["type"] == flower_type
                and b["color"] in remaining_needs.get(pavilion_id, {})
                and remaining_needs[pavilion_id][b["color"]] > 0
                for b in bouquets
            )
        ),

        # Prevent duplicate action
        NOT(
            GeneratedAction(
                parent_id=MATCH.node_id,
                action_type="unload",
                target_id=MATCH.pavilion_id
            )
        ),

        salience=900
    )
    def unload_at_pavilion(
        self,
        state, counter,
        child_id, node_id,
        x, y,
        bouquets, remaining_needs, trip_visited,
        g, path,
        pavilion_id, flower_type
    ):
        # Deep copy remaining_needs
        new_remaining_needs = {
            pid: dict(needs)
            for pid, needs in remaining_needs.items()
        }

        new_bouquets = list(bouquets)
        pav_needs = new_remaining_needs[pavilion_id]

        # Find and remove matching bouquets
        to_remove = []
        for bouquet in new_bouquets:
            if bouquet["type"] != flower_type:
                continue
            color = bouquet["color"]
            if color in pav_needs and pav_needs[color] > 0:
                to_remove.append(bouquet)
                pav_needs[color] -= 1
                if pav_needs[color] == 0:
                    del pav_needs[color]

        for bouquet in to_remove:
            new_bouquets.remove(bouquet)

        self.declare(
            RobotState(
                node_id=child_id,
                parent_id=node_id,
                x=x,
                y=y,
                bouquets=new_bouquets,
                remaining_needs=new_remaining_needs,
                trip_visited=list(trip_visited),
                g=g + 1,
                h=0.0,
                f=0.0,
                path=list(path) + [f"unload_{pavilion_id}"],
                status="open"
            )
        )

        self.declare(
            GeneratedAction(
                parent_id=node_id,
                action_type="unload",
                target_id=pavilion_id
            )
        )

        self.retract(counter)
        self.declare(NodeCounter(value=child_id + 1))
