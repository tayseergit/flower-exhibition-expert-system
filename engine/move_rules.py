from experta import *

from engine.facts import (
    RobotState,
    GridInfo,
    NodeCounter,
    GeneratedAction
)


class MoveRules:

    def create_child_state(
        self,
        counter_fact,
        child_id,
        parent_id,
        new_x,
        new_y,
        bouquets,
        trip_visited,
        remaining_needs,
        g,
        path,
        action_name
    ):
        new_g = g + 1
        new_trip_visited = list(trip_visited) + [(new_x, new_y)]
        new_path = list(path) + [action_name]

        self.declare(
            RobotState(
                node_id=child_id,
                parent_id=parent_id,
                x=new_x,
                y=new_y,
                bouquets=list(bouquets),
                trip_visited=new_trip_visited,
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
                parent_id=parent_id,
                action_type=action_name
            )
        )

        self.retract(counter_fact)
        self.declare(NodeCounter(value=child_id + 1))

    @Rule(
        AS.state << RobotState(
            node_id=MATCH.node_id,
            x=MATCH.x,
            y=MATCH.y,
            bouquets=MATCH.bouquets,
            trip_visited=MATCH.trip_visited,
            remaining_needs=MATCH.remaining_needs,
            g=MATCH.g,
            path=MATCH.path,
            status="active"
        ),
        AS.counter << NodeCounter(value=MATCH.child_id),
        GridInfo(max_x=MATCH.max_x),
        TEST(lambda x, max_x: x < max_x),
        TEST(lambda x, y, trip_visited: (x + 1, y) not in trip_visited),
        NOT(GeneratedAction(parent_id=MATCH.node_id, action_type="move_right"))
    )
    def move_right(self, counter, child_id, node_id, x, y, bouquets, trip_visited, remaining_needs, g, path, max_x):
        self.create_child_state(counter, child_id, node_id, x + 1, y, bouquets, trip_visited, remaining_needs, g, path, "move_right")

    @Rule(
        AS.state << RobotState(
            node_id=MATCH.node_id,
            x=MATCH.x,
            y=MATCH.y,
            bouquets=MATCH.bouquets,
            trip_visited=MATCH.trip_visited,
            remaining_needs=MATCH.remaining_needs,
            g=MATCH.g,
            path=MATCH.path,
            status="active"
        ),
        AS.counter << NodeCounter(value=MATCH.child_id),
        TEST(lambda x: x > 1),
        TEST(lambda x, y, trip_visited: (x - 1, y) not in trip_visited),
        NOT(GeneratedAction(parent_id=MATCH.node_id, action_type="move_left"))
    )
    def move_left(self, counter, child_id, node_id, x, y, bouquets, trip_visited, remaining_needs, g, path):
        self.create_child_state(counter, child_id, node_id, x - 1, y, bouquets, trip_visited, remaining_needs, g, path, "move_left")

    @Rule(
        AS.state << RobotState(
            node_id=MATCH.node_id,
            x=MATCH.x,
            y=MATCH.y,
            bouquets=MATCH.bouquets,
            trip_visited=MATCH.trip_visited,
            remaining_needs=MATCH.remaining_needs,
            g=MATCH.g,
            path=MATCH.path,
            status="active"
        ),
        AS.counter << NodeCounter(value=MATCH.child_id),
        TEST(lambda y: y > 1),
        TEST(lambda x, y, trip_visited: (x, y - 1) not in trip_visited),
        NOT(GeneratedAction(parent_id=MATCH.node_id, action_type="move_up"))
    )
    def move_up(self, counter, child_id, node_id, x, y, bouquets, trip_visited, remaining_needs, g, path):
        self.create_child_state(counter, child_id, node_id, x, y - 1, bouquets, trip_visited, remaining_needs, g, path, "move_up")

    @Rule(
        AS.state << RobotState(
            node_id=MATCH.node_id,
            x=MATCH.x,
            y=MATCH.y,
            bouquets=MATCH.bouquets,
            trip_visited=MATCH.trip_visited,
            remaining_needs=MATCH.remaining_needs,
            g=MATCH.g,
            path=MATCH.path,
            status="active"
        ),
        AS.counter << NodeCounter(value=MATCH.child_id),
        GridInfo(max_y=MATCH.max_y),
        TEST(lambda y, max_y: y < max_y),
        TEST(lambda x, y, trip_visited: (x, y + 1) not in trip_visited),
        NOT(GeneratedAction(parent_id=MATCH.node_id, action_type="move_down"))
    )
    def move_down(self, counter, child_id, node_id, x, y, bouquets, trip_visited, remaining_needs, g, path, max_y):
        self.create_child_state(counter, child_id, node_id, x, y + 1, bouquets, trip_visited, remaining_needs, g, path, "move_down")