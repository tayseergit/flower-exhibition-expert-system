from experta import *

from engine.facts import (
    RobotState,
    GeneratedAction
)


class SearchRules:
    """
    Search control rules:
      1. activate_best: picks the 'evaluated' node with lowest f
         and sets it to 'active' so move/load/unload rules can fire.
      2. close_active: after all child actions are generated from
         an active node, changes its status to 'closed'.

    Uses salience tiers based on f value to approximate A*:
      - lower f → higher salience → activated first
    """

    # -------------------------------------------------
    # Activation: pick best evaluated node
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
            h=MATCH.h,
            f=MATCH.f,
            path=MATCH.path,
            status="evaluated"
        ),

        # Only activate if no other node is currently active
        NOT(RobotState(status="active")),

        TEST(lambda f: f <= 5),

        salience=1000
    )
    def activate_f_low(
        self, state,
        node_id, x, y,
        bouquets, remaining_needs, trip_visited,
        g, h, f, path
    ):
        self.retract(state)
        self.declare(
            RobotState(
                node_id=node_id,
                x=x, y=y,
                bouquets=list(bouquets),
                remaining_needs=remaining_needs,
                trip_visited=list(trip_visited),
                g=g, h=h, f=f,
                path=list(path),
                status="active"
            )
        )

    @Rule(
        AS.state << RobotState(
            node_id=MATCH.node_id,
            x=MATCH.x,
            y=MATCH.y,
            bouquets=MATCH.bouquets,
            remaining_needs=MATCH.remaining_needs,
            trip_visited=MATCH.trip_visited,
            g=MATCH.g,
            h=MATCH.h,
            f=MATCH.f,
            path=MATCH.path,
            status="evaluated"
        ),

        NOT(RobotState(status="active")),

        TEST(lambda f: 5 < f <= 10),

        salience=900
    )
    def activate_f_medium(
        self, state,
        node_id, x, y,
        bouquets, remaining_needs, trip_visited,
        g, h, f, path
    ):
        self.retract(state)
        self.declare(
            RobotState(
                node_id=node_id,
                x=x, y=y,
                bouquets=list(bouquets),
                remaining_needs=remaining_needs,
                trip_visited=list(trip_visited),
                g=g, h=h, f=f,
                path=list(path),
                status="active"
            )
        )

    @Rule(
        AS.state << RobotState(
            node_id=MATCH.node_id,
            x=MATCH.x,
            y=MATCH.y,
            bouquets=MATCH.bouquets,
            remaining_needs=MATCH.remaining_needs,
            trip_visited=MATCH.trip_visited,
            g=MATCH.g,
            h=MATCH.h,
            f=MATCH.f,
            path=MATCH.path,
            status="evaluated"
        ),

        NOT(RobotState(status="active")),

        TEST(lambda f: 10 < f <= 20),

        salience=800
    )
    def activate_f_high(
        self, state,
        node_id, x, y,
        bouquets, remaining_needs, trip_visited,
        g, h, f, path
    ):
        self.retract(state)
        self.declare(
            RobotState(
                node_id=node_id,
                x=x, y=y,
                bouquets=list(bouquets),
                remaining_needs=remaining_needs,
                trip_visited=list(trip_visited),
                g=g, h=h, f=f,
                path=list(path),
                status="active"
            )
        )

    @Rule(
        AS.state << RobotState(
            node_id=MATCH.node_id,
            x=MATCH.x,
            y=MATCH.y,
            bouquets=MATCH.bouquets,
            remaining_needs=MATCH.remaining_needs,
            trip_visited=MATCH.trip_visited,
            g=MATCH.g,
            h=MATCH.h,
            f=MATCH.f,
            path=MATCH.path,
            status="evaluated"
        ),

        NOT(RobotState(status="active")),

        TEST(lambda f: f > 20),

        salience=700
    )
    def activate_f_very_high(
        self, state,
        node_id, x, y,
        bouquets, remaining_needs, trip_visited,
        g, h, f, path
    ):
        self.retract(state)
        self.declare(
            RobotState(
                node_id=node_id,
                x=x, y=y,
                bouquets=list(bouquets),
                remaining_needs=remaining_needs,
                trip_visited=list(trip_visited),
                g=g, h=h, f=f,
                path=list(path),
                status="active"
            )
        )

    # -------------------------------------------------
    # Close: after expansion is done, close the node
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
            h=MATCH.h,
            f=MATCH.f,
            path=MATCH.path,
            status="active"
        ),

        # Low salience so all move/load/unload rules fire first
        salience=-100
    )
    def close_active_node(
        self, state,
        node_id, x, y,
        bouquets, remaining_needs, trip_visited,
        g, h, f, path
    ):
        self.retract(state)
        self.declare(
            RobotState(
                node_id=node_id,
                x=x, y=y,
                bouquets=list(bouquets),
                remaining_needs=remaining_needs,
                trip_visited=list(trip_visited),
                g=g, h=h, f=f,
                path=list(path),
                status="closed"
            )
        )