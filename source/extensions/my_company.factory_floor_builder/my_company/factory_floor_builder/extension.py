import omni.ext
import omni.ui as ui
import omni.usd
from pxr import UsdGeom, Gf, Sdf
import random

# Machine definitions: name, shape, color (RGB), size
MACHINES = {
    "Conveyor Belt": {
        "shape": "cube",
        "color": (0.2, 0.6, 1.0),
        "size": (200, 20, 60),
        "icon": "🏭"
    },
    "Robot Arm": {
        "shape": "cylinder",
        "color": (0.0, 0.8, 0.4),
        "size": (30, 120, 30),
        "icon": "🦾"
    },
    "Press Machine": {
        "shape": "cube",
        "color": (1.0, 0.4, 0.2),
        "size": (80, 100, 80),
        "icon": "⚙️"
    },
    "Work Station": {
        "shape": "cube",
        "color": (0.8, 0.8, 0.2),
        "size": (100, 60, 100),
        "icon": "🔧"
    },
}

class FactoryFloorBuilderExtension(omni.ext.IExt):
    """Factory Floor Builder Extension"""

    def on_startup(self, ext_id):
        print("[Factory Floor Builder] Starting up")
        self._machine_counts = {name: 0 for name in MACHINES}
        self._window = None
        self._build_ui()

    def on_shutdown(self):
        print("[Factory Floor Builder] Shutting down")
        if self._window:
            self._window.destroy()
            self._window = None

    def _build_ui(self):
        self._window = ui.Window(
            "Factory Floor Builder",
            width=300,
            height=500
        )
        with self._window.frame:
            with ui.VStack(spacing=8):

                # Header
                ui.Label(
                    "🏭 NVIDIA Factory Floor Builder",
                    style={
                        "font_size": 16,
                        "color": 0xFF76B900,  # NVIDIA green
                        "margin": 8
                    }
                )
                ui.Separator()

                # Instructions
                ui.Label(
                    "Click a machine to place it in the scene:",
                    style={"margin": 4, "font_size": 13}
                )

                # Machine buttons
                for machine_name, props in MACHINES.items():
                    with ui.HStack(height=40, spacing=8):
                        # Place button
                        btn = ui.Button(
                            f"{props['icon']}  Add {machine_name}",
                            height=36,
                            style={
                                "background_color": 0xFF333333,
                                "color": 0xFFFFFFFF,
                                "font_size": 13,
                                "border_radius": 4,
                            }
                        )
                        btn.set_clicked_fn(
                            lambda m=machine_name: self._place_machine(m)
                        )

                ui.Separator()

                # Counters
                ui.Label(
                    "Machine Count:",
                    style={"font_size": 14, "color": 0xFF76B900}
                )
                self._counter_labels = {}
                for machine_name in MACHINES:
                    with ui.HStack(height=24):
                        ui.Label(
                            f"  {machine_name}:",
                            style={"font_size": 12}
                        )
                        lbl = ui.Label(
                            "0",
                            style={
                                "font_size": 12,
                                "color": 0xFF76B900
                            }
                        )
                        self._counter_labels[machine_name] = lbl

                ui.Separator()

                # Clear all button
                clear_btn = ui.Button(
                    "🗑️  Clear All Machines",
                    height=36,
                    style={
                        "background_color": 0xFF8B0000,
                        "color": 0xFFFFFFFF,
                        "font_size": 13,
                        "border_radius": 4,
                    }
                )
                clear_btn.set_clicked_fn(self._clear_all)

    def _place_machine(self, machine_name):
        """Place a machine prim in the USD scene"""
        stage = omni.usd.get_context().get_stage()
        if not stage:
            print("No stage found — open a stage first!")
            return

        props = MACHINES[machine_name]
        self._machine_counts[machine_name] += 1
        count = self._machine_counts[machine_name]

        # Create a safe prim name
        safe_name = machine_name.replace(" ", "_")
        prim_path = f"/Factory/{safe_name}_{count:02d}"

        # Random position on the factory floor
        x = random.uniform(-400, 400)
        z = random.uniform(-400, 400)
        y = props["size"][1] / 2  # sit on floor

        # Create the prim
        if props["shape"] == "cube":
            prim = UsdGeom.Cube.Define(stage, Sdf.Path(prim_path))
            prim.GetSizeAttr().Set(1.0)
            # Scale to machine size
            xform = UsdGeom.Xformable(prim)
            xform.ClearXformOpOrder()
            xform.AddTranslateOp().Set(Gf.Vec3d(x, y, z))
            xform.AddScaleOp().Set(
                Gf.Vec3d(props["size"][0], props["size"][1], props["size"][2])
            )
        else:  # cylinder
            prim = UsdGeom.Cylinder.Define(stage, Sdf.Path(prim_path))
            prim.GetRadiusAttr().Set(props["size"][0])
            prim.GetHeightAttr().Set(props["size"][1])
            xform = UsdGeom.Xformable(prim)
            xform.ClearXformOpOrder()
            xform.AddTranslateOp().Set(Gf.Vec3d(x, y, z))

        # Apply color
        r, g, b = props["color"]
        prim.GetPrim().CreateAttribute(
            "primvars:displayColor",
            Sdf.ValueTypeNames.Color3fArray
        ).Set([(r, g, b)])

        # Update counter label
        self._counter_labels[machine_name].text = str(count)
        print(f"[Factory Builder] Placed {machine_name} at ({x:.0f}, {y:.0f}, {z:.0f})")

    def _clear_all(self):
        """Remove all factory machines from the scene"""
        stage = omni.usd.get_context().get_stage()
        if not stage:
            return

        factory_prim = stage.GetPrimAtPath("/Factory")
        if factory_prim:
            stage.RemovePrim("/Factory")

        # Reset counters
        self._machine_counts = {name: 0 for name in MACHINES}
        for lbl in self._counter_labels.values():
            lbl.text = "0"

        print("[Factory Builder] Cleared all machines")