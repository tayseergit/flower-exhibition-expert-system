from engine.facts import *

def declare_initial_facts(engine, data):

    grid_x, grid_y = data["grid"]

    warehouse_x, warehouse_y = data["warehouse"]

    robot_x, robot_y = data["robot"]

    # Build initial remaining_needs from all pavilions
    initial_remaining_needs = {}
    for pav in data["pavilions"]:
        initial_remaining_needs[pav["id"]] = dict(pav["needs"])

    engine.declare(
        GridInfo(
            max_x=grid_x,
            max_y=grid_y
        )
    )

    engine.declare(
        WarehousePos(
            x=warehouse_x,
            y=warehouse_y
        )
    )

    engine.declare(
        MaxLoad(
            value=data["max_load"]
        )
    )
    engine.declare(
     NodeCounter(value=1)
    )

    engine.declare(
        MaxDepth(
            value=data["max_depth"]
        )
    )

    engine.declare(
        RobotState(
            node_id=0,

            x=robot_x,
            y=robot_y,

            bouquets=[],

            trip_visited=[(robot_x, robot_y)],

            remaining_needs=initial_remaining_needs,

            g=0,

            h=0.0,

            f=0.0,

            path=[],

            status="open"
        )
    )

    for pavilion in data["pavilions"]:

        engine.declare(
            Pavilion(
                id=pavilion["id"],

                flower_type=pavilion["flower_type"],

                x=pavilion["x"],
                y=pavilion["y"],

                total_needs=pavilion["total_needs"]
            )
        )