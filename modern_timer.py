import tkinter as tk
from tkinter import font
import os


class RoundedButton(tk.Canvas):
    def __init__(self, parent, text, command, bg_color, fg_color,
                 width=110, height=40, radius=20):
        super().__init__(parent, width=width, height=height,
                         bg=parent["bg"], highlightthickness=0)

        self.command = command
        self.bg_color = bg_color
        self.fg_color = fg_color
        self._text = text
        self.radius = radius
        self.width = width
        self.height = height

        self.hover = False
        self.pressed = False
        self.draw_button(text)

        # interactions
        self.bind("<Button-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

    def draw_button(self, text):
        # Clear then draw shadow + rounded button + text
        self.delete("all")
        r = self.radius
        w = self.width
        h = self.height

        # shadow
        shadow_offset = 4
        shadow_color = "#cfd8e3"

        # shadow arcs
        self.create_arc((shadow_offset + 0, shadow_offset + 0, shadow_offset + r * 2, shadow_offset + r * 2), start=90,
                        extent=90, fill=shadow_color, outline=shadow_color)
        self.create_arc((shadow_offset + w - r * 2, shadow_offset + 0, shadow_offset + w, shadow_offset + r * 2), start=0,
                        extent=90, fill=shadow_color, outline=shadow_color)
        self.create_arc((shadow_offset + 0, shadow_offset + h - r * 2, shadow_offset + r * 2, shadow_offset + h), start=180,
                        extent=90, fill=shadow_color, outline=shadow_color)
        self.create_arc((shadow_offset + w - r * 2, shadow_offset + h - r * 2, shadow_offset + w, shadow_offset + h), start=270,
                        extent=90, fill=shadow_color, outline=shadow_color)

        # shadow rects
        self.create_rectangle((shadow_offset + r, shadow_offset + 0, shadow_offset + w - r, shadow_offset + h),
                              fill=shadow_color, outline=shadow_color)
        self.create_rectangle((shadow_offset + 0, shadow_offset + r, shadow_offset + w, shadow_offset + h - r),
                              fill=shadow_color, outline=shadow_color)

        # button body (on top of shadow)
        # button base
        self.create_arc((0, 0, r * 2, r * 2), start=90, extent=90, fill=self.bg_color, outline=self.bg_color)
        self.create_arc((w - r * 2, 0, w, r * 2), start=0, extent=90, fill=self.bg_color, outline=self.bg_color)
        self.create_arc((0, h - r * 2, r * 2, h), start=180, extent=90, fill=self.bg_color, outline=self.bg_color)
        self.create_arc((w - r * 2, h - r * 2, w, h), start=270, extent=90, fill=self.bg_color, outline=self.bg_color)

        self.create_rectangle((r, 0, w - r, h), fill=self.bg_color, outline=self.bg_color)
        self.create_rectangle((0, r, w, h - r), fill=self.bg_color, outline=self.bg_color)

        # helper: blend two hex colors
        def hex_to_rgb(c):
            c = c.lstrip('#')
            return tuple(int(c[i:i+2], 16) for i in (0, 2, 4))

        def rgb_to_hex(t):
            return '#%02x%02x%02x' % t

        def blend(a, b, t):
            ra, ga, ba = hex_to_rgb(a)
            rb, gb, bb = hex_to_rgb(b)
            return rgb_to_hex((int(ra + (rb - ra) * t), int(ga + (gb - ga) * t), int(ba + (bb - ba) * t)))

        # interaction adjustments
        base_bg = self.bg_color
        if self.pressed:
            base_bg = blend(self.bg_color, '#000000', 0.07)
        elif self.hover:
            base_bg = blend(self.bg_color, '#ffffff', 0.12)

        # Glass highlight: a lighter strip on the top half
        top_gloss = blend(base_bg, '#ffffff', 0.75)
        gloss_h = int(h * 0.45)
        rg = max(2, r - 4)
        # draw top gloss as rounded shape (approx)
        self.create_arc((0, 0, rg*2, rg*2), start=90, extent=90, fill=top_gloss, outline=top_gloss)
        self.create_arc((w-rg*2, 0, w, rg*2), start=0, extent=90, fill=top_gloss, outline=top_gloss)
        self.create_rectangle((rg, 0, w-rg, gloss_h), fill=top_gloss, outline=top_gloss)

        # subtle lower shade
        lower_shade = blend(base_bg, '#000000', 0.06)
        shade_h = int(h * 0.22)
        self.create_arc((0, h-shade_h*2, rg*2, h), start=180, extent=90, fill=lower_shade, outline=lower_shade)
        self.create_arc((w-rg*2, h-shade_h*2, w, h), start=270, extent=90, fill=lower_shade, outline=lower_shade)
        self.create_rectangle((rg, h-shade_h, w-rg, h), fill=lower_shade, outline=lower_shade)

        # border
        border_color = blend(self.bg_color, '#000000', 0.06)
        self.create_arc((0, 0, r * 2, r * 2), start=90, extent=90, outline=border_color)
        self.create_arc((w - r * 2, 0, w, r * 2), start=0, extent=90, outline=border_color)
        self.create_arc((0, h - r * 2, r * 2, h), start=180, extent=90, outline=border_color)
        self.create_arc((w - r * 2, h - r * 2, w, h), start=270, extent=90, outline=border_color)
        self.create_rectangle((r, 0, w - r, h), outline=border_color)

        # text (bigger, bolder)
        fam = self.timer_font[0] if hasattr(self, 'timer_font') else 'Montserrat'
        text_x = w / 2
        # if pressed, nudge down/right
        nudge_x = 1 if self.pressed else 0
        nudge_y = 1 if self.pressed else 0

        # draw centered label (no icon)
        self.create_text(text_x + nudge_x, h / 2 + nudge_y, text=text, fill=self.fg_color, font=(fam, 12, "bold"))

    # interaction handlers
    def _on_enter(self, event=None):
        self.hover = True
        self.config(cursor='hand2')
        self.draw_button(self._text)

    def _on_leave(self, event=None):
        self.hover = False
        self.pressed = False
        self.draw_button(self._text)

    def _on_press(self, event=None):
        self.pressed = True
        self.draw_button(self._text)
        # call command after small delay so press visual shows
        try:
            self.after(80, self.command)
        except Exception:
            pass

    def _on_release(self, event=None):
        self.pressed = False
        self.draw_button(self._text)


class ModernTimer:
    def __init__(self):
        # root
        self.root = tk.Tk()
        self.root.title("Modern Timer")
        self.root.geometry("520x200")
        self.root.resizable(False, False)

        # state
        self.running = False
        self.milliseconds = 0

        # default fonts
        self.timer_font = ("Segoe UI", 56, "bold")
        self.title_font = ("Segoe UI", 15, "bold")

        # try load Montserrat first, then Norse
        mont_files = ["Montserrat-Regular.ttf", "Montserrat.ttf", "Montserrat.otf"]
        mont_path = next((os.path.join(os.getcwd(), f) for f in mont_files if os.path.exists(os.path.join(os.getcwd(), f))), None)
        if mont_path:
            try:
                font.Font(root=self.root, name="Montserrat", file=mont_path)
                self.timer_font = ("Montserrat", 56, "bold")
                self.title_font = ("Montserrat", 15, "bold")
            except Exception:
                pass
        else:
            norse_path = os.path.join(os.getcwd(), "Norsebold.otf")
            if os.path.exists(norse_path):
                try:
                    font.Font(root=self.root, name="Norse", file=norse_path)
                    self.timer_font = ("Norse", 56, "bold")
                    self.title_font = ("Norse", 15, "bold")
                except Exception:
                    pass

        # small ms font derived from family
        fam = self.timer_font[0] if isinstance(self.timer_font, (list, tuple)) else str(self.timer_font)
        self.ms_font = (fam, 5)

        # UI
        self.setup_ui()
        self.apply_glass_theme()

    def setup_ui(self):
        self.container = tk.Frame(self.root)
        self.container.pack(expand=True, padx=12, pady=8)

        self.title = tk.Label(self.container, text="COUNT UP TIMER", font=self.title_font)
        self.title.pack(pady=(10, 6))

        # top layout: timer on left, buttons on right
        self.top_frame = tk.Frame(self.container)
        self.top_frame.pack(pady=6)

        # time area
        self.time_frame = tk.Frame(self.top_frame)
        self.time_frame.pack(side="left")

        self.main_time_label = tk.Label(self.time_frame, text="00:00:00", font=self.timer_font, bd=0, highlightthickness=0)
        self.main_time_label.pack(side="left")

        # millisecond label: placed inline next to seconds, larger size 15
        self.ms_font = (self.timer_font[0], 15)
        self.ms_label = tk.Label(self.time_frame, text=".000", font=self.ms_font, bd=0, highlightthickness=0)
        self.ms_label.pack(side="left", padx=(8, 0), pady=(10, 0))

        # buttons to the right, stacked vertically (toggle + reset)
        self.button_frame = tk.Frame(self.top_frame)
        self.button_frame.pack(side="left", padx=24)

        self.toggle_btn = RoundedButton(self.button_frame, "Start", self.toggle, "#2ecc71", "white", width=120, height=44, radius=14)
        self.toggle_btn.grid(row=0, column=0, pady=6)

        self.reset_btn = RoundedButton(self.button_frame, "Reset", self.reset, "#3498db", "white", width=120, height=44, radius=14)
        self.reset_btn.grid(row=1, column=0, pady=6)

    def update_timer(self):
        if self.running:
            self.milliseconds += 10
            total_ms = self.milliseconds
            hrs = total_ms // 3600000
            mins = (total_ms % 3600000) // 60000
            secs = (total_ms % 60000) // 1000
            ms = total_ms % 1000

            self.main_time_label.config(text=f"{hrs:02d}:{mins:02d}:{secs:02d}")
            self.ms_label.config(text=f".{ms:03d}")
            self.root.after(10, self.update_timer)

    def start(self):
        if not self.running:
            self.running = True
            if not hasattr(self, 'milliseconds'):
                self.milliseconds = 0
            self.update_timer()
            # update toggle button label
            try:
                self.toggle_btn._text = "Stop"
                self.toggle_btn.draw_button(self.toggle_btn._text)
            except Exception:
                pass

    def stop(self):
        self.running = False
        try:
            self.toggle_btn._text = "Start"
            self.toggle_btn.draw_button(self.toggle_btn._text)
        except Exception:
            pass

    def reset(self):
        self.running = False
        self.milliseconds = 0
        self.main_time_label.config(text="00:00:00")
        self.ms_label.config(text=".000")
        try:
            self.toggle_btn._text = "Start"
            self.toggle_btn.draw_button(self.toggle_btn._text)
        except Exception:
            pass

    def apply_glass_theme(self):
        bg = "#eaf6ff"
        glass_bg = "#ffffff"
        title_fg = "#083754"
        time_fg = "#0b6171"
        btn_bg = "#ffffff"
        btn_fg = "#0b6171"

        self.root.configure(bg=bg)
        self.container.configure(bg=glass_bg, bd=1, relief="flat", highlightthickness=0)
        self.top_frame.configure(bg=glass_bg)
        self.time_frame.configure(bg=glass_bg)
        self.button_frame.configure(bg=glass_bg)

        self.title.configure(bg=glass_bg, fg=title_fg)
        self.main_time_label.configure(bg=glass_bg, fg=time_fg)
        self.ms_label.configure(bg=glass_bg, fg=time_fg)

        for btn in (getattr(self, 'toggle_btn', None), getattr(self, 'reset_btn', None)):
            if not btn:
                continue
            btn.bg_color = btn_bg
            btn.fg_color = btn_fg
            try:
                btn.configure(bg=glass_bg)
                btn.delete("all")
                btn.draw_button(btn._text)
            except Exception:
                pass

        # bind spacebar to toggle
        try:
            self.root.bind_all('<space>', self._space_pressed)
        except Exception:
            pass

    def toggle(self):
        # unified start/stop
        if not self.running:
            self.start()
        else:
            self.stop()

    def _space_pressed(self, event=None):
        # show press animation then toggle
        try:
            if hasattr(self, 'toggle_btn'):
                self.toggle_btn.pressed = True
                self.toggle_btn.draw_button(self.toggle_btn._text)

            def do_toggle():
                self.toggle()
                if hasattr(self, 'toggle_btn'):
                    self.toggle_btn.pressed = False
                    self.toggle_btn.draw_button(self.toggle_btn._text)

            self.root.after(120, do_toggle)
        except Exception:
            pass


if __name__ == "__main__":
    app = ModernTimer()
    app.root.mainloop()
