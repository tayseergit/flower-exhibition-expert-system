from experta import *

from engine.facts import (
    RobotState,
    WarehousePos,
    MaxLoad,
    Pavilion,
    NodeCounter,
    GeneratedAction
)


class LoadRules:
    """
    Loading rules: robot loads bouquets at the warehouse.

    load_one_color_for_pavilion:
      - Robot must be at warehouse
      - Robot must be empty (no bouquets)
      - Picks ONE color from remaining_needs for ONE pavilion
      - Loads min(needed_count, max_load) bouquets of that color
      - Resets trip_visited (new trip starts)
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

        WarehousePos(
            x=MATCH.x,
            y=MATCH.y
        ),

        Pavilion(
            id=MATCH.pavilion_id,
            flower_type=MATCH.flower_type
        ),

        MaxLoad(value=MATCH.max_load),

        AS.counter << NodeCounter(value=MATCH.child_id),

        # Robot must be empty
        TEST(lambda bouquets: len(bouquets) == 0),

        # Pavilion still has remaining needs
        TEST(lambda remaining_needs, pavilion_id:
            pavilion_id in remaining_needs
            and len(remaining_needs[pavilion_id]) > 0
        ),

        # Prevent duplicate action generation
        NOT(
            GeneratedAction(
                parent_id=MATCH.node_id,
                action_type="load",
                target_id=MATCH.pavilion_id
            )
        ),

        salience=800
    )
    def load_for_pavilion(
        self,
        state, counter,
        child_id, node_id,
        x, y,
        bouquets, remaining_needs, trip_visited,
        g, path,
        pavilion_id, flower_type,
        max_load
    ):
        # Build bouquets for this pavilion from its remaining needs
        pav_needs = dict(remaining_needs[pavilion_id])
        loaded_bouquets = []
        loaded_count = 0

        for color in sorted(pav_needs.keys()):
            count_needed = pav_needs[color]
            can_load = min(count_needed, max_load - loaded_count)

            for _ in range(can_load):
                loaded_bouquets.append({
                    "type": flower_type,
                    "color": color
                })
                loaded_count += 1

            if loaded_count >= max_load:
                break

        new_g = g + 1
        new_path = list(path) + [f"load_{pavilion_id}"]

        self.declare(
            RobotState(
                node_id=child_id,
                parent_id=node_id,
                x=x,
                y=y,
                bouquets=loaded_bouquets,
                trip_visited=[(x, y)],
                remaining_needs=remaining_needs,
                g=new_g,
                h=0.0,
                f=0.0,
                path=new_path,
                status="open"
            )
        )

        self.declare(
            GeneratedAction(
                parent_id=node_id,
                action_type="load",
                target_id=pavilion_id
            )
        )

        self.retract(counter)
        self.declare(NodeCounter(value=child_id + 1))