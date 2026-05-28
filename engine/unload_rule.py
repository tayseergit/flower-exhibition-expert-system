from experta import *

from engine.facts import (
    RobotState,
    Pavilion,
    NodeCounter,
    GeneratedAction
)


class UnloadRules:

    def get_unloadable_bouquets(self, bouquets, pavilion_type, pavilion_needs):
        unloadable = []

        for bouquet in bouquets:
            color = bouquet["color"]
            flower_type = bouquet["type"]

            if flower_type == pavilion_type:
                if color in pavilion_needs:
                    if pavilion_needs[color] > 0:
                        unloadable.append(bouquet)

        return unloadable

    def apply_unload(self, bouquets, remaining_needs, pavilion_id, unloadable):
        new_bouquets = list(bouquets)
        new_remaining_needs = {
            pid: dict(needs)
            for pid, needs in remaining_needs.items()
        }

        for bouquet in unloadable:
            color = bouquet["color"]

            if bouquet in new_bouquets:
                new_bouquets.remove(bouquet)

            new_remaining_needs[pavilion_id][color] -= 1

            if new_remaining_needs[pavilion_id][color] == 0:
                del new_remaining_needs[pavilion_id][color]

        return new_bouquets, new_remaining_needs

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

        AS.counter << NodeCounter(
            value=MATCH.child_id
        ),

        TEST(
            lambda bouquets, flower_type, remaining_needs, pavilion_id:
            len([
                bouquet for bouquet in bouquets
                if bouquet["type"] == flower_type
                and bouquet["color"] in remaining_needs[pavilion_id]
                and remaining_needs[pavilion_id][bouquet["color"]] > 0
            ]) > 0
        ),

        NOT(
            GeneratedAction(
                parent_id=MATCH.node_id,
                action=P(lambda action, pavilion_id: action == f"unload_{pavilion_id}")
            )
        ),

        salience=900
    )
    def unload_at_pavilion(
        self,
        state,
        counter,
        child_id,
        node_id,
        x,
        y,
        bouquets,
        remaining_needs,
        trip_visited,
        g,
        path,
        pavilion_id,
        flower_type
    ):
        pavilion_needs = remaining_needs[pavilion_id]

        unloadable = self.get_unloadable_bouquets(
            bouquets,
            flower_type,
            pavilion_needs
        )

        new_bouquets, new_remaining_needs = self.apply_unload(
            bouquets,
            remaining_needs,
            pavilion_id,
            unloadable
        )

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
                action=f"unload_{pavilion_id}"
            )
        )

        self.retract(counter)
        self.declare(NodeCounter(value=child_id + 1))