from input_parser.parser import parse_input_file
from exhibition_ui import show_ui
from experta import *

from engine.initializer import declare_initial_facts

from engine.heuristic_rules import HeuristicRules
from engine.search_rules import SearchRules
from engine.move_rules import MoveRules
from engine.load_rules import LoadRules
from engine.unload_rules import UnloadRules
from engine.goal_rules import GoalRules


class FlowerEngine(
    KnowledgeEngine,
    HeuristicRules,
    SearchRules,
    MoveRules,
    LoadRules,
    UnloadRules,
    GoalRules
):
    pass


engine = FlowerEngine()
engine.reset()

data = parse_input_file("input/exhibition.txt")
declare_initial_facts(engine, data)

print("=== INITIAL FACTS ===")
for fact_id, fact in engine.facts.items():
    print(f"  {fact_id}: {fact.__class__.__name__} -> {dict(fact)}")

print("\n=== RUN ENGINE ===")
engine.run()

print("\n=== FINAL FACTS ===")
final_path = None
for fact_id, fact in engine.facts.items():
    name = fact.__class__.__name__
    if name == "GoalReached":
        final_path = list(fact["path"])
    if name == "RobotState":
        status = dict(fact).get("status", "?")
        if status in ("closed", "evaluated", "open"):
            continue
    print(f"  {fact_id}: {name} -> {dict(fact)}")

if final_path is not None:
    print(f"\nStarting UI with path: {final_path}")
    show_ui(data, final_path)
else:
    print("\nNo solution found, cannot start UI.")