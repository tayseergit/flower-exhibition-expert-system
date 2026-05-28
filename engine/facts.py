from experta import *


# ========== Environment Facts ==========

class GridInfo(Fact):
    """Grid boundaries."""
    max_x = Field(int, mandatory=True)
    max_y = Field(int, mandatory=True)


class WarehousePos(Fact):
    """Warehouse location (static)."""
    x = Field(int, mandatory=True)
    y = Field(int, mandatory=True)


class MaxLoad(Fact):
    """Maximum bouquets the robot can carry per trip."""
    value = Field(int, mandatory=True)


class MaxDepth(Fact):
    """Maximum search depth."""
    value = Field(int, mandatory=True)


# ========== Dynamic State ==========

class RobotState(Fact):
    """Each instance is one node in the A* search tree."""
    node_id = Field(int, mandatory=True)
    parent_id = Field(int, mandatory=False)

    x = Field(int, mandatory=True)
    y = Field(int, mandatory=True)

    bouquets = Field(list, mandatory=True)
    trip_visited = Field(list, mandatory=True)
    remaining_needs = Field(dict, mandatory=True)

    g = Field(int, mandatory=True)
    h = Field(float, mandatory=True)
    f = Field(float, mandatory=True)

    path = Field(list, mandatory=True)
    status = Field(str, mandatory=True)


# ========== Static Pavilion ==========

class Pavilion(Fact):
    """Static pavilion info. Needs are tracked in RobotState.remaining_needs."""
    id = Field(str, mandatory=True)
    flower_type = Field(str, mandatory=True)
    x = Field(int, mandatory=True)
    y = Field(int, mandatory=True)
    total_needs = Field(dict, mandatory=True)


# ========== Search Control ==========

class NodeCounter(Fact):
    """Auto-incrementing counter for unique node IDs."""
    value = Field(int, mandatory=True)


class GeneratedAction(Fact):
    """Tracks which actions have already been generated from a parent node."""
    parent_id = Field(int, mandatory=True)
    action_type = Field(str, mandatory=True)
    target_id = Field(str, mandatory=False)


class GoalReached(Fact):
    """Declared when a goal state is found."""
    node_id = Field(int, mandatory=True)
    cost = Field(int, mandatory=True)
    path = Field(list, mandatory=True)