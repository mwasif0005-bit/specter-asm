import tkinter as tk
import math
import random

# Audio Engine import
from ui.audio_effects import CyberAudioEngine

class CyberRadarWidget(tk.Canvas):
    def __init__(self, parent, width=220, height=220, bg="#040d07", **kwargs):
        super().__init__(parent, width=width, height=height, bg=bg, highlightthickness=0, **kwargs)
        self.w = width
        self.h = height
        self.cx = width // 2
        self.cy = height // 2
        self.radius = min(self.cx, self.cy) - 15

        self.angle = 0
        self.is_scanning = False
        self.blips = []
        self.center_text = "STANDBY"
        self.center_color = "#00ff66"

        self.draw_radar_base()

    def draw_radar_base(self):
        """Draws tactical background circles and crosshairs."""
        self.delete("all")

        # Concentric circular grid lines
        for r_factor in [0.33, 0.66, 1.0]:
            r = self.radius * r_factor
            self.create_oval(
                self.cx - r, self.cy - r, self.cx + r, self.cy + r,
                outline="#083818", width=1, dash=(3, 3) if r_factor < 1.0 else ()
            )

        # Crosshairs (+ axes)
        self.create_line(self.cx - self.radius, self.cy, self.cx + self.radius, self.cy, fill="#083818", width=1)
        self.create_line(self.cx, self.cy - self.radius, self.cx, self.cy + self.radius, fill="#083818", width=1)

        # Status text in center if idle
        if not self.is_scanning:
            self.create_text(
                self.cx, self.cy,
                text=self.center_text,
                fill=self.center_color,
                font=("Consolas", 11, "bold")
            )

    def add_target_blip(self, color="#00ff66"):
        """Adds a discovered endpoint as a glowing dot on the radar and plays a sound."""
        r = random.uniform(20, self.radius - 10)
        theta = random.uniform(0, 2 * math.pi)
        bx = self.cx + r * math.cos(theta)
        by = self.cy + r * math.sin(theta)
        self.blips.append({"x": bx, "y": by, "life": 1.0, "color": color})

        CyberAudioEngine.play_target_blip()

    def start_sweep(self):
        """Starts continuous Hollywood radar rotation."""
        self.is_scanning = True
        self.blips = []
        self._animate()

    def stop_sweep(self, final_grade="GRADE A", grade_color="#00ff66"):
        """Stops sweep and triggers normal chime OR emergency alarm based on grade."""
        self.is_scanning = False
        self.center_text = final_grade
        self.center_color = grade_color
        self.draw_radar_base()

        # Check if the posture grade indicates high risk / failure
        is_bad_score = any(bad in final_grade for bad in ["GRADE D", "GRADE F"]) or (grade_color in ["#ef4444", "#dc2626", "#f97316"])

        if is_bad_score:
            # 4-Second Emergency Danger Siren ("Tee... Tee... Tee...")
            CyberAudioEngine.play_critical_alarm_4s()
        else:
            # Standard mission locked chime
            CyberAudioEngine.play_target_locked()

    def _animate(self):
        if not self.is_scanning:
            return

        self.draw_radar_base()

        # 1. Draw Rotating Sweep Line (Beam)
        rad = math.radians(self.angle)
        ex = self.cx + self.radius * math.cos(rad)
        ey = self.cy + self.radius * math.sin(rad)
        self.create_line(self.cx, self.cy, ex, ey, fill="#00ff66", width=2)

        # Soft trail
        for trail in range(1, 6):
            trad = math.radians(self.angle - trail * 4)
            tx = self.cx + self.radius * math.cos(trad)
            ty = self.cy + self.radius * math.sin(trad)
            color = "#043818" if trail > 3 else "#075e29"
            self.create_line(self.cx, self.cy, tx, ty, fill=color, width=1)

        # 2. Draw & Fade Blips
        for b in list(self.blips):
            bx, by = b["x"], b["y"]
            dot_color = b["color"] if b["life"] > 0.5 else "#065f2c"
            self.create_oval(bx - 3, by - 3, bx + 3, by + 3, fill=dot_color, outline="")
            b["life"] -= 0.03
            if b["life"] <= 0:
                self.blips.remove(b)

        # 3. Rotating Compass
        deg_text = f"{int(self.angle)}° SCAN"
        self.create_text(self.cx, self.cy + self.radius + 8, text=deg_text, fill="#00ff66", font=("Consolas", 8))

        # Periodic sonar ping
        if int(self.angle) % 90 == 0:
            CyberAudioEngine.play_radar_sweep_ping()

        self.angle = (self.angle + 6) % 360
        self.after(30, self._animate)
