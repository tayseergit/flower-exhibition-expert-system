import tkinter as tk
import time

class ExhibitionUI:
    def __init__(self, data, path):
        self.data = data
        self.path = path
        self.step_idx = 0
        
        # UI configuration
        self.cell_size = 80
        self.grid_x, self.grid_y = data["grid"]
        
        # State tracking
        self.rx, self.ry = data["robot"]
        self.wx, self.wy = data["warehouse"]
        self.max_load = data["max_load"]
        self.robot_bouquets = []
        
        # Deep copy of pavilions for state tracking
        self.pavilions = {}
        for p in data["pavilions"]:
            self.pavilions[p["id"]] = {
                "x": p["x"],
                "y": p["y"],
                "flower_type": p["flower_type"],
                "needs": dict(p["total_needs"])
            }
            
        # Tkinter Setup
        self.root = tk.Tk()
        self.root.title("Smart Flower Exhibition")
        
        canvas_width = (self.grid_x + 2) * self.cell_size
        canvas_height = (self.grid_y + 2) * self.cell_size
        
        self.canvas = tk.Canvas(self.root, width=canvas_width, height=canvas_height, bg="white")
        self.canvas.pack(padx=20, pady=20)
        
        self.status_label = tk.Label(self.root, text="Starting...", font=("Arial", 14))
        self.status_label.pack(pady=10)
        
        self.draw_grid()
        self.root.after(1000, self.step_animation)

    def draw_grid(self):
        self.canvas.delete("all")
        
        # Draw cells
        for x in range(1, self.grid_x + 1):
            for y in range(1, self.grid_y + 1):
                x1 = x * self.cell_size
                y1 = y * self.cell_size
                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size
                self.canvas.create_rectangle(x1, y1, x2, y2, outline="lightgray")
                
        # Draw Warehouse
        wx1 = self.wx * self.cell_size
        wy1 = self.wy * self.cell_size
        self.canvas.create_rectangle(wx1, wy1, wx1 + self.cell_size, wy1 + self.cell_size, fill="#d3e3fd", outline="blue")
        self.canvas.create_text(wx1 + self.cell_size/2, wy1 + self.cell_size/2, text="Warehouse", font=("Arial", 10, "bold"))
        
        # Draw Pavilions
        for pid, p in self.pavilions.items():
            px1 = p["x"] * self.cell_size
            py1 = p["y"] * self.cell_size
            self.canvas.create_rectangle(px1, py1, px1 + self.cell_size, py1 + self.cell_size, fill="#e8f5e9", outline="green")
            
            # Needs text
            needs_str = f"{pid} ({p['flower_type']})"
            for color, count in p["needs"].items():
                if count > 0:
                    needs_str += f"\n{color}: {count}"
                    
            self.canvas.create_text(px1 + self.cell_size/2, py1 + self.cell_size/2, text=needs_str, font=("Arial", 8))
            
        # Draw Robot
        rx1 = self.rx * self.cell_size + 10
        ry1 = self.ry * self.cell_size + 10
        rx2 = rx1 + self.cell_size - 20
        ry2 = ry1 + self.cell_size - 20
        self.canvas.create_oval(rx1, ry1, rx2, ry2, fill="#ffcc00", outline="orange", width=2)
        
        # Robot cargo text
        cargo_str = "Robot"
        if self.robot_bouquets:
            counts = {}
            for b in self.robot_bouquets:
                counts[b["color"]] = counts.get(b["color"], 0) + 1
            for color, count in counts.items():
                cargo_str += f"\n{color}:{count}"
                
        self.canvas.create_text(rx1 + (self.cell_size-20)/2, ry1 + (self.cell_size-20)/2, text=cargo_str, font=("Arial", 8, "bold"))

    def step_animation(self):
        if self.step_idx >= len(self.path):
            self.status_label.config(text="Finished! Goal Reached.", fg="green")
            return
            
        action = self.path[self.step_idx]
        self.status_label.config(text=f"Step {self.step_idx + 1}/{len(self.path)}: {action}")
        
        self._apply_action(action)
        self.draw_grid()
        
        self.step_idx += 1
        self.root.after(800, self.step_animation)  # 800ms delay between steps

    def _apply_action(self, action):
        if action == "move_right":
            self.rx += 1
        elif action == "move_left":
            self.rx -= 1
        elif action == "move_up":
            self.ry -= 1
        elif action == "move_down":
            self.ry += 1
        elif action.startswith("load_"):
            pid = action.split("_")[1]
            p = self.pavilions[pid]
            loaded_count = len(self.robot_bouquets)
            
            for color in sorted(p["needs"].keys()):
                count_needed = p["needs"][color]
                can_load = min(count_needed, self.max_load - loaded_count)
                
                for _ in range(can_load):
                    self.robot_bouquets.append({
                        "type": p["flower_type"],
                        "color": color
                    })
                    loaded_count += 1
                    
                if loaded_count >= self.max_load:
                    break
                    
        elif action.startswith("unload_"):
            pid = action.split("_")[1]
            p = self.pavilions[pid]
            
            to_remove = []
            for b in self.robot_bouquets:
                if b["type"] == p["flower_type"]:
                    color = b["color"]
                    if color in p["needs"] and p["needs"][color] > 0:
                        to_remove.append(b)
                        p["needs"][color] -= 1
                        
            for b in to_remove:
                self.robot_bouquets.remove(b)

    def start(self):
        self.root.mainloop()

def show_ui(data, path):
    ui = ExhibitionUI(data, path)
    ui.start()
