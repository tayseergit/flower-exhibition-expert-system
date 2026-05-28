# engine/heuristic.py

def manhattan_distance(x1, y1, x2, y2):
    return abs(x1 - x2) + abs(y1 - y2)


def all_pavilions_completed(pavilions):
    for pavilion in pavilions:
        for count in pavilion["needs"].values():
            if count > 0:
                return False

    return True


def pavilion_needs_bouquet(pavilion, bouquets):
 

    if pavilion["flower_type"] is None:
        return False

    for bouquet in bouquets:

        bouquet_type = bouquet["type"]
        bouquet_color = bouquet["color"]

        if bouquet_type != pavilion["flower_type"]:
            continue

        if bouquet_color not in pavilion["needs"]:
            continue

        if pavilion["needs"][bouquet_color] > 0:
            return True

    return False


def compute_heuristic(
    robot_x,
    robot_y,
    robot_bouquets,
    warehouse_x,
    warehouse_y,
    pavilions
):
    """
    h(n) calculation
    """

    # Goal state
    if (
        all_pavilions_completed(pavilions)
        and len(robot_bouquets) == 0
    ):
        return 0

    # Robot empty -> go to warehouse
    if len(robot_bouquets) == 0:
        return manhattan_distance(
            robot_x,
            robot_y,
            warehouse_x,
            warehouse_y
        )

    # Robot carries bouquets
    nearest_distance = float("inf")

    for pavilion in pavilions:

        if pavilion_needs_bouquet(
            pavilion,
            robot_bouquets
        ):

            distance = manhattan_distance(
                robot_x,
                robot_y,
                pavilion["x"],
                pavilion["y"]
            )

            nearest_distance = min(
                nearest_distance,
                distance
            )

    # If no pavilion needs current bouquets
    if nearest_distance == float("inf"):

        return manhattan_distance(
            robot_x,
            robot_y,
            warehouse_x,
            warehouse_y
        )

    return nearest_distance