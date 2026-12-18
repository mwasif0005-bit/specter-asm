import tkinter as tk
import math

class CyberWorldMapWidget(tk.Canvas):
    """
    Dark Cyber-Ops World Telemetry Map.
    Draws stylized continent polygons, lat/lon grid, origin node (Pakistan),
    and an animated laser trace arc to the resolved target coordinates.
    """
    def __init__(self, parent, width=620, height=240, bg="#020804", **kwargs):
        super().__init__(parent, width=width, height=height, bg=bg, highlightthickness=0, **kwargs)
        self.w = width
        self.h = height

        # Origin Coordinates: Multan / Pakistan (approx 30.2 N, 71.5 E)
        self.origin_lat = 30.2
        self.origin_lon = 71.5

        self.target_lat = None
        self.target_lon = None
        self.target_label = ""
        self.arc_progress = 0.0
        self.pulse_radius = 4
        self.animating = False

        self.draw_base_map()

    def _latlon_to_xy(self, lat, lon):
        """Converts geographic coordinates (-90..90, -180..180) to Canvas X, Y."""
        x = (lon + 180.0) * (self.w / 360.0)
        y = (90.0 - lat) * (self.h / 180.0)
        return x, y

    def draw_base_map(self):
        self.delete("all")

        # 1. Subtle Tactical Grid Lines
        for gx in range(0, self.w, 40):
            self.create_line(gx, 0, gx, self.h, fill="#051c0d", width=1)
        for gy in range(0, self.h, 30):
            self.create_line(0, gy, self.w, gy, fill="#051c0d", width=1)

        # Equator & Prime Meridian
        eq_x, eq_y = self._latlon_to_xy(0, 0)
        self.create_line(0, eq_y, self.w, eq_y, fill="#083818", dash=(2, 4))
        self.create_line(eq_x, 0, eq_x, self.h, fill="#083818", dash=(2, 4))

        # 2. Stylized Continent Polygons (Simplified Vector Coordinates)
        continents = [
            # North America
            [(70, -165), (72, -130), (60, -65), (45, -60), (25, -80), (15, -85), (20, -105), (32, -117), (55, -135)],
            # South America
            [(10, -75), (5, -50), (-15, -38), (-35, -55), (-54, -68), (-40, -73), (-10, -78)],
            # Europe
            [(36, -9), (43, -9), (58, 5), (70, 25), (65, 50), (45, 45), (38, 25), (40, 15)],
            # Africa
            [(35, -5), (32, 32), (12, 50), (-10, 40), (-34, 20), (-25, 14), (5, 8), (5, -10), (20, -17)],
            # Asia
            [(70, 55), (72, 130), (60, 165), (35, 140), (20, 110), (1, 103), (8, 77), (24, 67), (30, 48), (42, 50)],
            # Australia
            [(-12, 130), (-18, 146), (-37, 150), (-35, 115), (-20, 115)]
        ]

        for poly in continents:
            pts = []
            for lat, lon in poly:
                px, py = self._latlon_to_xy(lat, lon)
                pts.extend([px, py])
            self.create_polygon(pts, fill="#062110", outline="#0d5c2b", width=1)

        # 3. Draw Origin Beacon (Pakistan)
        ox, oy = self._latlon_to_xy(self.origin_lat, self.origin_lon)
        self.create_oval(ox - 4, oy - 4, ox + 4, oy + 4, fill="#38bdf8", outline="#ffffff", width=1)
        self.create_text(ox, oy + 12, text="HQ [PK]", fill="#38bdf8", font=("Consolas", 8, "bold"))

    def trace_route(self, target_lat, target_lon, label="TARGET"):
        """Starts animated laser trace from HQ to target coordinates."""
        self.target_lat = float(target_lat)
        self.target_lon = float(target_lon)
        self.target_label = label
        self.arc_progress = 0.0
        self.pulse_radius = 3
        self.animating = True
        self._animate_trace()

    def _animate_trace(self):
        if not self.animating or self.target_lat is None:
            return

        self.draw_base_map()

        ox, oy = self._latlon_to_xy(self.origin_lat, self.origin_lon)
        tx, ty = self._latlon_to_xy(self.target_lat, self.target_lon)

        # Calculate curved bezier control point (arch upwards like satellite trajectory)
        mx = (ox + tx) / 2.0
        my = min(oy, ty) - 45.0

        # Draw curved trajectory up to self.arc_progress
        steps = 40
        max_step = int(steps * self.arc_progress)
        prev_x, prev_y = ox, oy

        for i in range(1, max_step + 1):
            t = i / float(steps)
            # Quadratic Bezier formula
            bx = (1 - t)**2 * ox + 2 * (1 - t) * t * mx + t**2 * tx
            by = (1 - t)**2 * oy + 2 * (1 - t) * t * my + t**2 * ty
            self.create_line(prev_x, prev_y, bx, by, fill="#00ff66", width=2)
            prev_x, prev_y = bx, by

        # Moving laser head dot
        self.create_oval(prev_x - 3, prev_y - 3, prev_x + 3, prev_y + 3, fill="#ffffff", outline="#00ff66")

        if self.arc_progress < 1.0:
            self.arc_progress = min(1.0, self.arc_progress + 0.05)
        else:
            # Target locked! Draw pulsing red radar ring on target city
            r = self.pulse_radius
            self.create_oval(tx - r, ty - r, tx + r, ty + r, outline="#ef4444", width=2)
            self.create_oval(tx - 4, ty - 4, tx + 4, ty + 4, fill="#ef4444", outline="#ffffff")
            self.create_text(tx, ty - 14, text=f"LOCKED: {self.target_label}", fill="#ef4444", font=("Consolas", 8, "bold"))

            self.pulse_radius += 1
            if self.pulse_radius > 14:
                self.pulse_radius = 4

        self.after(40, self._animate_trace)
        