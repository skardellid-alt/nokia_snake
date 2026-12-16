import random
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Line, Rectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.widget import Widget

GRID_COLS = 20
GRID_ROWS = 20

NOKIA_BG = (0.608, 0.737, 0.059, 1)
NOKIA_MID = (0.545, 0.675, 0.059, 1)
NOKIA_DARK = (0.059, 0.220, 0.059, 1)
NOKIA_BODY = (0.145, 0.180, 0.240, 1)
NOKIA_BTN = (0.820, 0.840, 0.860, 1)
NOKIA_BTN_PRESS = (0.650, 0.680, 0.710, 1)
NOKIA_BTN_SHADOW = (0.080, 0.100, 0.140, 1)


class RetroButton(Button):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0, 0, 0, 0)
        self.color = (0.08, 0.12, 0.18, 1)
        self.bold = True
        self.bind(pos=self.draw_btn, size=self.draw_btn, state=self.draw_btn)

    def draw_btn(self, *_args):
        self.canvas.before.clear()
        if self.width <= 0 or self.height <= 0:
            return
        down = self.state == "down"
        off = 2 if down else 0
        with self.canvas.before:
            Color(*NOKIA_BTN_SHADOW)
            Rectangle(pos=(self.x, self.y), size=(self.width, self.height))
            Color(*(NOKIA_BTN_PRESS if down else NOKIA_BTN))
            Rectangle(pos=(self.x + off, self.y + (4 - off)), size=(self.width - 2, self.height - 4))
            Color(*NOKIA_DARK)
            Line(rectangle=(self.x + off, self.y + (4 - off), self.width - 2, self.height - 4), width=1.5)


class SnakeBoard(Widget):
    def __init__(self, on_score, on_over, **kwargs):
        super().__init__(**kwargs)
        self.on_score = on_score
        self.on_over = on_over
        self._touch_start = None
        self.reset_game()
        self.bind(pos=self.redraw, size=self.redraw)

    def reset_game(self):
        sx, sy = GRID_COLS // 2, GRID_ROWS // 2
        self.snake = [(sx, sy), (sx - 1, sy), (sx - 2, sy)]
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.score = 0
        self.game_over = False
        self.spawn_food()
        self.on_score(self.score)
        self.on_over(False)
        self.redraw()

    def set_direction(self, new_dir):
        if self.game_over:
            return
        dx, dy = new_dir
        cdx, cdy = self.direction
        if (dx + cdx == 0) and (dy + cdy == 0):
            return
        self.next_direction = (dx, dy)

    def spawn_food(self):
        free = [(x, y) for x in range(GRID_COLS) for y in range(GRID_ROWS) if (x, y) not in self.snake]
        self.food = random.choice(free) if free else None

    def step(self, _dt):
        if self.game_over:
            return
        self.direction = self.next_direction
        hx, hy = self.snake[0]
        dx, dy = self.direction
        nh = (hx + dx, hy + dy)
        if not (0 <= nh[0] < GRID_COLS and 0 <= nh[1] < GRID_ROWS) or nh in self.snake[:-1]:
            self.game_over = True
            self.on_over(True)
            self.redraw()
            return
        self.snake.insert(0, nh)
        if self.food is not None and nh == self.food:
            self.score += 1
            self.on_score(self.score)
            self.spawn_food()
        else:
            self.snake.pop()
        self.redraw()

    def redraw(self, *_args):
        self.canvas.clear()
        if self.width <= 0 or self.height <= 0:
            return
        cell = min((self.width - 16) / GRID_COLS, (self.height - 16) / GRID_ROWS)
        bw, bh = cell * GRID_COLS, cell * GRID_ROWS
        ox = self.x + (self.width - bw) / 2.0
        oy = self.y + (self.height - bh) / 2.0

        with self.canvas:
            Color(*NOKIA_BG)
            Rectangle(pos=self.pos, size=self.size)
            Color(*NOKIA_MID)
            Rectangle(pos=(ox, oy), size=(bw, bh))
            Color(*NOKIA_BG)
            Rectangle(pos=(ox + 2, oy + 2), size=(bw - 4, bh - 4))
            Color(*NOKIA_DARK)
            Line(rectangle=(ox - 3, oy - 3, bw + 6, bh + 6), width=2.0)

            if self.food is not None:
                fx, fy = self.food
                bx, by, sub = ox + fx * cell, oy + fy * cell, cell / 3.0
                Color(*NOKIA_DARK)
                Rectangle(pos=(bx + sub, by), size=(sub, cell))
                Rectangle(pos=(bx, by + sub), size=(cell, sub))
                Color(*NOKIA_BG)
                Rectangle(pos=(bx + sub, by + sub), size=(sub, sub))

            gap = max(1.2, cell * 0.1)
            for idx, (sx, sy) in enumerate(self.snake):
                px, py = ox + sx * cell + gap, oy + sy * cell + gap
                ps = max(2.0, cell - 2 * gap)
                Color(*NOKIA_DARK)
                Rectangle(pos=(px, py), size=(ps, ps))
                if idx == 0:
                    Color(*NOKIA_BG)
                    eye = max(1.5, ps * 0.25)
                    Rectangle(pos=(px + ps * 0.2, py + ps * 0.55), size=(eye, eye))

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            self._touch_start = touch.pos
            return True
        return super().on_touch_down(touch)

    def on_touch_up(self, touch):
        if self._touch_start is not None and self.collide_point(*touch.pos):
            dx, dy = touch.x - self._touch_start[0], touch.y - self._touch_start[1]
            self._touch_start = None
            if max(abs(dx), abs(dy)) > 25:
                self.set_direction(((1, 0) if dx > 0 else (-1, 0)) if abs(dx) > abs(dy) else ((0, 1) if dy > 0 else (0, -1)))
            return True
        return super().on_touch_up(touch)


class NokiaSnakeApp(App):
    def build(self):
        Window.clearcolor = NOKIA_BODY
        try:
            Window.size = (420, 740)
        except Exception:
            pass

        root = BoxLayout(orientation="vertical", padding=14, spacing=10)
        root.add_widget(Label(text="N O K I A", font_size="20sp", bold=True, color=(0.85, 0.88, 0.92, 1), size_hint=(1, 0.05)))

        lcd_box = BoxLayout(orientation="vertical", size_hint=(1, 0.65), padding=6, spacing=2)
        with lcd_box.canvas.before:
            Color(*NOKIA_DARK)
            self.lcd_out = Rectangle(pos=lcd_box.pos, size=lcd_box.size)
            Color(*NOKIA_BG)
            self.lcd_in = Rectangle(pos=(lcd_box.x + 5, lcd_box.y + 5), size=(lcd_box.width - 10, lcd_box.height - 10))

        def upd_lcd(inst, *_):
            self.lcd_out.pos, self.lcd_out.size = inst.pos, inst.size
            self.lcd_in.pos = (inst.x + 5, inst.y + 5)
            self.lcd_in.size = (max(0, inst.width - 10), max(0, inst.height - 10))

        lcd_box.bind(pos=upd_lcd, size=upd_lcd)

        top_bar = BoxLayout(size_hint=(1, 0.11), padding=(8, 0))
        self.score_lbl = Label(text="PONT: 0000", font_size="20sp", bold=True, color=NOKIA_DARK)
        self.stat_lbl = Label(text="SNAKE II", font_size="18sp", bold=True, color=NOKIA_DARK)
        top_bar.add_widget(self.score_lbl)
        top_bar.add_widget(self.stat_lbl)

        self.board = SnakeBoard(self.upd_score, self.upd_over, size_hint=(1, 0.89))
        lcd_box.add_widget(top_bar)
        lcd_box.add_widget(self.board)
        root.add_widget(lcd_box)

        menu_bar = BoxLayout(size_hint=(1, 0.08), padding=(60, 0))
        rst_btn = RetroButton(text="-- UJ JATEK --", font_size="16sp")
        rst_btn.bind(on_press=lambda _: self.board.reset_game())
        menu_bar.add_widget(rst_btn)
        root.add_widget(menu_bar)

        pad = GridLayout(cols=3, rows=2, size_hint=(1, 0.22), spacing=10)
        pad.add_widget(Widget())
        b_up = RetroButton(text="2 [FEL]", font_size="16sp")
        b_up.bind(on_press=lambda _: self.board.set_direction((0, 1)))
        pad.add_widget(b_up)
        pad.add_widget(Widget())

        b_left = RetroButton(text="4 [BAL]", font_size="16sp")
        b_left.bind(on_press=lambda _: self.board.set_direction((-1, 0)))
        b_down = RetroButton(text="8 [LE]", font_size="16sp")
        b_down.bind(on_press=lambda _: self.board.set_direction((0, -1)))
        b_right = RetroButton(text="6 [JOBB]", font_size="16sp")
        b_right.bind(on_press=lambda _: self.board.set_direction((1, 0)))
        pad.add_widget(b_left)
        pad.add_widget(b_down)
        pad.add_widget(b_right)
        root.add_widget(pad)

        Clock.schedule_interval(self.board.step, 0.16)
        return root

    def upd_score(self, s):
        self.score_lbl.text = f"PONT: {s:04d}"

    def upd_over(self, over):
        self.stat_lbl.text = "VEGE!" if over else "SNAKE II"


if __name__ == "__main__":
    try:
        NokiaSnakeApp().run()
    except Exception as e:
        import traceback
        traceback.print_exc()
     
