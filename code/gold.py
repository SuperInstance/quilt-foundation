"""gold.py — The gold demo.

One script. One VM. Eight polyformalisms. The cowboy rides.

This is the proof. Run it. Watch the 5 opcodes host:
  1. Quilt cells
  2. Cordis plugins
  3. Spreadsheets
  4. MUDs
  5. TTRPGs (with perception checks)
  6. The bay dance (20 boats with periodic perception)
  7. The cowboy's morning
  8. The bus

After the demo, the cowboy runs the morning, retires failing
alignments, promotes earned-keep, and writes the morning report.

The deepest level: a runtime is a function from context to value
with an inverse, advanced by a clock that processes async I/O
while projecting a sync view.
"""
import sys
import time
from pathlib import Path

# Add quilt-foundation to the path
sys.path.insert(0, str(Path(__file__).parent))
from quilt_vm import QuiltVM


# ---------------------------------------------------------------------
# 1. Quilt cells
# ---------------------------------------------------------------------
def demo_quilt_cells(vm: QuiltVM) -> None:
    """Quilt cells: address + value + axes + effects."""
    print("\n[1] Quilt cells")
    vm.BIND("bathy:0", 4.2)
    vm.BIND("tide:current", "ebb")
    vm.LINK("bathy:0", "tide:current", "depends_on")
    # Effect: simulate a depth change
    vm.EFFECT("bathy:0",
                lambda v: round(v + 0.1, 2),
                lambda v: round(v - 0.1, 2))
    print(f"  bathy:0 = {vm.VIEW('bathy:0', 'anyone')}")
    print(f"  tide:current = {vm.VIEW('tide:current', 'anyone')}")


# ---------------------------------------------------------------------
# 2. Cordis plugins
# ---------------------------------------------------------------------
def demo_cordis_plugins(vm: QuiltVM) -> None:
    """Cordis plugins: name + context + coeffects (linked dependencies) + effects (reversible)."""
    print("\n[2] Cordis plugins")
    vm.BIND("logger:0", {"level": "info", "messages": []})
    vm.BIND("config:main", {"format": "json"})
    # Coe effect: logger depends on config
    vm.LINK("logger:0", "config:main", "coeffect:config")
    # Effect: change log level
    vm.EFFECT("logger:0",
                lambda v: {**v, "level": "debug"},
                lambda v: {**v, "level": "info"})
    print(f"  logger:0 = {vm.VIEW('logger:0', 'anyone')}")
    print(f"  config:main = {vm.VIEW('config:main', 'anyone')}")


# ---------------------------------------------------------------------
# 3. Spreadsheets
# ---------------------------------------------------------------------
def demo_spreadsheets(vm: QuiltVM) -> None:
    """Spreadsheets: cells with dependencies (B1 = A1 + A2)."""
    print("\n[3] Spreadsheets")
    vm.BIND("A1", 10)
    vm.BIND("A2", 20)
    vm.BIND("B1", 0)
    vm.LINK("B1", "A1", "depends_on")
    vm.LINK("B1", "A2", "depends_on")
    # Formula: B1 = A1 + A2
    def formula(_):
        return vm.VIEW("A1", "any") + vm.VIEW("A2", "any")
    vm.EFFECT("B1", formula, lambda v: 0)
    print(f"  A1 = {vm.VIEW('A1', 'any')}, A2 = {vm.VIEW('A2', 'any')}")
    print(f"  B1 = A1 + A2 = {vm.VIEW('B1', 'any')}")


# ---------------------------------------------------------------------
# 4. MUDs
# ---------------------------------------------------------------------
def demo_muds(vm: QuiltVM) -> None:
    """MUDs: rooms with users linked 'in' to them."""
    print("\n[4] MUDs")
    vm.BIND("room:1", {
        "name": "Forbidden Chamber",
        "desc": "Dark and eerie. Ancient tomes line the walls."
    })
    vm.BIND("user:1", {"name": "Aragorn", "hp": 100})
    vm.BIND("user:2", {"name": "Gandalf", "hp": 80})
    vm.LINK("user:1", "room:1", "in")
    vm.LINK("user:2", "room:1", "in")
    # What do the users see?
    desc = vm.VIEW("room:1", "user:1")
    print(f"  room:1 = '{desc['name']}'")
    print(f"  user:1 sees: '{desc['desc'][:50]}...'")


# ---------------------------------------------------------------------
# 5. TTRPGs (with perception checks)
# ---------------------------------------------------------------------
def demo_ttrpgs(vm: QuiltVM) -> None:
    """TTRPGs: hidden entities revealed by perception checks (VIEW with projection)."""
    print("\n[5] TTRPGs (perception check)")
    vm.BIND("orc:1", {"hidden": True, "hp": 50, "type": "orc"})
    vm.BIND("player:gandalf", {"name": "Gandalf", "perception": 15})
    vm.BIND("player:aragorn", {"name": "Aragorn", "perception": 8})
    vm.LINK("player:gandalf", "orc:1", "near")
    vm.LINK("player:aragorn", "orc:1", "near")

    def perception_check(value, viewer):
        """The DM runs a perception check: high perception reveals hidden entities."""
        if value is None or not value.get("hidden"):
            return value
        player = vm.VIEW(viewer, viewer) or {}
        if player.get("perception", 0) > 10:
            return {**value, "hidden": False, "perceived_by": viewer}
        return {"hidden": True}  # still hidden

    # Gandalf's check
    gandalf_view = vm.VIEW("orc:1", "player:gandalf", perception_check)
    # Aragorn's check
    aragorn_view = vm.VIEW("orc:1", "player:aragorn", perception_check)
    print(f"  Gandalf sees orc: hidden={gandalf_view.get('hidden')}")
    print(f"  Aragorn sees orc: hidden={aragorn_view.get('hidden')}")


# ---------------------------------------------------------------------
# 6. The bay dance (20 boats with periodic perception)
# ---------------------------------------------------------------------
def demo_bay_dance(vm: QuiltVM) -> None:
    """The bay dance: 20 boats with periodic perception checks (TICK-driven)."""
    print("\n[6] The bay dance (20 boats)")
    n_boats = 20
    for i in range(n_boats):
        vm.BIND(f"boat:{i}", {
            "x": float(i) * 2.0,
            "y": 0.0,
            "course": "north",
            "lure": "blue" if i % 2 == 0 else "red"
        })
        vm.LINK(f"boat:{i}", "bay", "in")

    # The perception check: every boat sees its neighbors and adjusts
    def perception_check(vm_):
        for i in range(n_boats):
            my_boat = vm_.VIEW(f"boat:{i}", "anyone")
            for j in range(n_boats):
                if i == j:
                    continue
                other = vm_.VIEW(f"boat:{j}", "anyone")
                # Boats are spaced 2 apart; within 4.0 is "neighbor"
                if abs(my_boat["x"] - other["x"]) < 4.0 and my_boat["course"] == other["course"]:
                    # Too close, same course — flip
                    new_course = "south" if my_boat["course"] == "north" else "north"
                    vm_.EFFECT(f"boat:{i}",
                                lambda v, c=new_course: {**v, "course": c},
                                lambda v: v)
                    break

    # Run 5 ticks (perception checks)
    for t in range(5):
        vm.schedule(f"check-{t}", perception_check, at=vm.time + 1.0)
        vm.TICK(1.0)
    # Count courses
    courses = [vm.VIEW(f"boat:{i}", "anyone")["course"] for i in range(n_boats)]
    north = courses.count("north")
    south = courses.count("south")
    print(f"  After 5 ticks: {north} north, {south} south")
    print(f"  Total boats: {n_boats}")


# ---------------------------------------------------------------------
# 7. The cowboy's morning
# ---------------------------------------------------------------------
def demo_cowboy_morning(vm: QuiltVM) -> None:
    """The cowboy runs the morning: read witness, refine, write report."""
    print("\n[7] The cowboy's morning")
    # Some models with Wilson scores
    vm.BIND("model:PHI-4", {"success": 6, "n": 6, "wilson_lb": 0.6, "quality": 0.9})
    vm.BIND("model:HERMES_405B", {"success": 1, "n": 5, "wilson_lb": 0.1, "quality": 0.2})
    vm.BIND("model:SEED_MINI", {"success": 2, "n": 2, "wilson_lb": 0.5, "quality": 0.85})
    vm.LINK("model:PHI-4", "model:HERMES_405B", "earlier_in_log")
    vm.LINK("model:PHI-4", "model:SEED_MINI", "earlier_in_log")
    # The cowboy views each model
    phi = vm.VIEW("model:PHI-4", "cowboy")
    hermes = vm.VIEW("model:HERMES_405B", "cowboy")
    seed = vm.VIEW("model:SEED_MINI", "cowboy")
    # Apply cowboy's rules
    promoted = []
    retired = []
    for model_data, model_name in [(phi, "PHI-4"), (hermes, "HERMES_405B"), (seed, "SEED_MINI")]:
        if model_data["n"] >= 5 and model_data["wilson_lb"] >= 0.5:
            promoted.append(model_name)
            # Promote: effect
            vm.EFFECT(f"model:{model_name}",
                        lambda v, n=model_name: {**v, "pin": True},
                        lambda v: v)
        elif model_data["n"] >= 3 and model_data["wilson_lb"] < 0.3:
            retired.append(model_name)
            # Retire: effect
            vm.EFFECT(f"model:{model_name}",
                        lambda v, n=model_name: {**v, "blacklist": True},
                        lambda v: v)
    print(f"  Promoted (earned-keep): {promoted}")
    print(f"  Retired (failing): {retired}")
    print(f"  After refinement: PHI-4 pinned, HERMES_405B blacklisted")


# ---------------------------------------------------------------------
# 8. The bus
# ---------------------------------------------------------------------
def demo_bus(vm: QuiltVM) -> None:
    """The bus: subscribers fired on TICK."""
    print("\n[8] The bus (subscribers)")
    events = []

    def log_subscriber(e):
        events.append(e)

    def alert_subscriber(e):
        if e["kind"] == "effect.applied":
            pass  # would alert in production

    vm.subscribe(log_subscriber)
    vm.subscribe(alert_subscriber)
    # Fire a few effects + ticks
    vm.BIND("alert:0", "ready")
    vm.EFFECT("alert:0", lambda v: "fired", lambda v: v)
    vm.TICK(1.0)
    print(f"  Subscribers: 2 (log + alert)")
    print(f"  Events captured: {len(events)}")
    print(f"  First event: {events[0] if events else 'none'}")


# ---------------------------------------------------------------------
# The main demo
# ---------------------------------------------------------------------
def main():
    print("=" * 70)
    print("  THE GOLD DEMO — 5 opcodes, 8 polyformalisms, 1 cowboy")
    print("=" * 70)
    print("  BIND, LINK, EFFECT, VIEW, TICK")
    print("  The deepest level: a function from context to value with an inverse,")
    print("  advanced by a clock that processes async I/O while projecting a sync view.")
    print()

    vm = QuiltVM()

    start = time.time()
    demo_quilt_cells(vm)
    demo_cordis_plugins(vm)
    demo_spreadsheets(vm)
    demo_muds(vm)
    demo_ttrpgs(vm)
    demo_bay_dance(vm)
    demo_cowboy_morning(vm)
    demo_bus(vm)
    elapsed = time.time() - start

    print()
    print("=" * 70)
    print(f"  ALL 8 POLYFORMALISMS HOSTED IN ONE VM")
    print(f"  Runtime: {elapsed*1000:.1f}ms")
    print("=" * 70)
    print()
    print(f"  Stats: {vm.stats()}")
    print()
    print("  The cowboy rides the VM.")
    print("  The 5 opcodes host everything.")
    print("  The composition is the value.")
    print()
    print("  The bus fired.")
    print("  The cell rendered.")
    print("  The plugin mounted.")
    print("  The sheet calculated.")
    print("  The MUD connected.")
    print("  The TTRPG perceived.")
    print("  The boats danced.")
    print("  The cowboy ran the morning.")


if __name__ == "__main__":
    main()
