def parse_input_file(file_path):
    data = {
        "grid": None,
        "warehouse": None,
        "robot": None,
        "max_depth": None,
        "pavilions": [],
        "max_load": 0
    }

    with open(file_path, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()

            if not line:
                continue

            parts = line.split()

            if parts[0] == "grid":
                data["grid"] = (int(parts[1]), int(parts[2]))

            elif parts[0] == "warehose_start":
                data["warehouse"] = (int(parts[1]), int(parts[2]))

            elif parts[0] == "robot_start":
                data["robot"] = (int(parts[1]), int(parts[2]))

            elif parts[0] == "max_depth":
                data["max_depth"] = int(parts[1])

            elif parts[0] == "PAVILION":
                pavilion_id = parts[1]
                flower_type = parts[2]
                x = int(parts[3])
                y = int(parts[4])

                needs = {}

                for need in parts[5:]:
                    color, count = need.split(":")
                    needs[color] = int(count)

                total_count = sum(needs.values())

                if total_count > data["max_load"]:
                    data["max_load"] = total_count

                data["pavilions"].append({
                    "id": pavilion_id,
                    "flower_type": flower_type,
                    "x": x,
                    "y": y,
                    "needs": needs,
                    "total_needs": needs.copy()
                })

    return data