from experta import *

from engine.facts import (
    RobotState,
    GoalReached
)


class GoalRules:
    """
    Goal detection: all remaining_needs empty AND robot carries no bouquets.
    When found, declares GoalReached and prints the solution.
    """

    @Rule(
        RobotState(
            node_id=MATCH.node_id,
            bouquets=MATCH.bouquets,
            remaining_needs=MATCH.remaining_needs,
            g=MATCH.g,
            path=MATCH.path,
            status="evaluated"
        ),

        TEST(lambda bouquets: len(bouquets) == 0),
        TEST(lambda remaining_needs:
            all(len(v) == 0 for v in remaining_needs.values())
        ),

        NOT(GoalReached()),

        salience=10000
    )
    def detect_goal(
        self,
        node_id, bouquets, remaining_needs,
        g, path
    ):
        print("\n" + "=" * 50)
        print("  GOAL REACHED!")
        print("=" * 50)
        print(f"  Node ID : {node_id}")
        print(f"  Cost (g): {g}")
        print(f"  Path    : {path}")
        print("=" * 50 + "\n")

        self.declare(
            GoalReached(
                node_id=node_id,
                cost=g,
                path=list(path)
            )
        )

        self.halt()
