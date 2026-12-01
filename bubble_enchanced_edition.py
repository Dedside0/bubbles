import math
import os
import random
import tkinter as tk
from PIL import Image, ImageDraw, ImageTk

W, H = 1280, 720
bubbles, effects, cache = {}, [], {}
score, time_left, running, tick, timer_id = 0, 30, True, 0, None
pil_img = Image.open("bbl.png").convert("RGBA")


# кэш нужен чтобы картинки не удалялись из за сборщика мусора и чтобы из за resize не лагало
def get_photo(size):
    if size not in cache:
        cache[size] = ImageTk.PhotoImage(pil_img.resize((size, size), Image.Resampling.LANCZOS))
    return cache[size]


win = tk.Tk()
win.title("Лопни пузыри")
win.geometry(f"{W}x{H}")
win.resizable(False, False)

hud = tk.Frame(win, bg="#071424", padx=20, pady=10)
hud.pack(side=tk.TOP, fill=tk.X)

score_lbl = tk.Label(hud, text="Счёт: 0", font=("Arial", 20, "bold"), fg="#ffffff", bg="#071424")
score_lbl.pack(side=tk.LEFT, padx=(0, 30))

timer_lbl = tk.Label(hud, text=f"Время: {time_left}с", font=("Arial", 20, "bold"), fg="#ffd166", bg="#071424")
timer_lbl.pack(side=tk.LEFT)

tk.Button(hud, text="Заново", font=("Arial", 13, "bold"), command=lambda: restart()).pack(side=tk.RIGHT)

canvas = tk.Canvas(win, width=W, height=H, bg="#0b1e36", highlightthickness=0)
canvas.pack(fill=tk.BOTH, expand=True)

#кружочки рисует на фон
for _ in range(30):
    bx, by, br = random.randint(0, W), random.randint(0, H), random.randint(2, 5)
    canvas.create_oval(bx - br, by - br, bx + br, by + br, fill="#163254", outline="")


def pop(b_id):
    global score
    if not running or b_id not in bubbles:
        return
    d = bubbles.pop(b_id)
    canvas.delete(b_id)

    pts = max(1, round(150 / d["size"]))
    score += pts
    score_lbl.config(text=f"Счёт: {score}")

    r = d["size"] // 3
    ring = canvas.create_oval(d["x"] - r, d["y"] - r, d["x"] + r, d["y"] + r, outline="#caf0f8", width=3)
    txt = canvas.create_text(d["x"], d["y"] - 10, text=f"+{pts}", font=("Arial", 16, "bold"), fill="#90e0ef")
    effects.append([ring, txt, d["x"], d["y"], r, 14])


def spawn():
    if running:
        size = random.randint(36, 140)
        x, y = random.randint(size, W - size), H + size // 2
        b_id = canvas.create_image(x, y, image=get_photo(size))
        bubbles[b_id] = {
            "x": float(x), "y": float(y), "bx": float(x), "size": size,
            "spd": random.uniform(2.0, 5.2), "amp": random.uniform(10, 30),
            "freq": random.uniform(0.03, 0.07), "ph": random.uniform(0, math.tau),
        }
        canvas.tag_bind(b_id, "<Button-1>", lambda e, i=b_id: pop(i))
    win.after(max(160, 380 - score // 15), spawn)


def loop():
    global tick
    tick += 1
    if running:
        for b_id, d in list(bubbles.items()):
            d["y"] -= d["spd"]
            d["x"] = d["bx"] + math.sin(tick * d["freq"] + d["ph"]) * d["amp"]
            canvas.coords(b_id, d["x"], d["y"])
            if d["y"] < -d["size"]:
                del bubbles[b_id]
                canvas.delete(b_id)

    for eff in list(effects):
        eff[5] -= 1
        eff[4] += 4
        eff[3] -= 2.5
        canvas.coords(eff[0], eff[2] - eff[4], eff[3] - eff[4], eff[2] + eff[4], eff[3] + eff[4])
        canvas.coords(eff[1], eff[2], eff[3])
        if eff[5] <= 0:
            canvas.delete(eff[0])
            canvas.delete(eff[1])
            effects.remove(eff)

    win.after(16, loop)


def countdown():
    global time_left, running, timer_id
    if not running:
        return
    time_left -= 1
    timer_lbl.config(text=f"Время: {max(0, time_left)}с")
    if time_left <= 0:
        running = False
        canvas.create_rectangle(W // 2 - 210, H // 2 - 80, W // 2 + 210, H // 2 + 80,
                                fill="#071424", outline="#4cc9f0", width=2, tags="over")
        canvas.create_text(W // 2, H // 2 - 22, text="Время вышло!", font=("Arial", 26, "bold"), fill="#fff", tags="over")
        canvas.create_text(W // 2, H // 2 + 24, text=f"Итоговый счёт: {score}", font=("Arial", 19), fill="#ffd166", tags="over")
    else:
        timer_id = win.after(1000, countdown)


def restart():
    global score, time_left, running, timer_id
    if timer_id is not None:
        win.after_cancel(timer_id)
    score, time_left, running = 0, 45, True
    for b_id in list(bubbles):
        canvas.delete(b_id)
    bubbles.clear()
    canvas.delete("over")
    score_lbl.config(text="Счёт: 0")
    timer_lbl.config(text=f"Время: {time_left}с")
    timer_id = win.after(1000, countdown)


spawn()
loop()
timer_id = win.after(1000, countdown)
win.mainloop()
