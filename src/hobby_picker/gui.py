"""Tkinter questionnaire: start page, one question per page, top 3 on the last page."""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import ttk

from hobby_picker.logic import DEFAULT_CSV, MAX_SCORE, QUESTIONS, Question, load_hobbies, top_n

TITLE_FONT = ("TkDefaultFont", 24, "bold")
HEADING_FONT = ("TkDefaultFont", 14, "bold")


class HobbyApp(ttk.Frame):
    def __init__(self, root: tk.Tk, hobbies: list[dict[str, str]]) -> None:
        super().__init__(root, padding=24)
        self.hobbies = hobbies
        self.answers: dict[str, str] = {}
        self.step = -1  # -1 = start page, 0..n-1 = questions, n = result page
        self.choice = tk.StringVar()
        self.pack(fill="both", expand=True)
        self.show()

    # --- navigation -------------------------------------------------------------------------

    def show(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()
        if self.step < 0:
            self.show_start()
        elif self.step < len(QUESTIONS):
            self.show_question(QUESTIONS[self.step])
        else:
            self.show_result()

    def next(self) -> None:
        if 0 <= self.step < len(QUESTIONS):
            self.answers[QUESTIONS[self.step].key] = self.choice.get()
        self.step += 1
        self.show()

    def back(self) -> None:
        self.step -= 1
        self.show()

    def restart(self) -> None:
        self.answers.clear()
        self.step = -1
        self.show()

    # --- pages ------------------------------------------------------------------------------

    def show_start(self) -> None:
        ttk.Label(self, text="Get a hobby", font=TITLE_FONT).pack(pady=(40, 10))
        ttk.Label(self, text="Beantwoord een paar vragen en krijg je top 3.").pack(pady=(0, 30))
        ttk.Button(self, text="Volgende", command=self.next).pack()

    def show_question(self, question: Question) -> None:
        ttk.Label(self, text=f"Vraag {self.step + 1} van {len(QUESTIONS)}").pack(anchor="w")
        ttk.Label(self, text=question.text, font=HEADING_FONT, wraplength=480).pack(
            anchor="w", pady=(4, 12)
        )

        self.choice.set(self.answers.get(question.key, ""))

        # The button row is created first so its buttons are children of the frame itself;
        # a button created before the frame would be stacked underneath it and stay hidden.
        buttons = ttk.Frame(self)
        next_button = ttk.Button(buttons, text="Volgende", command=self.next)
        if not self.choice.get():
            next_button.state(["disabled"])

        for option in question.options:
            ttk.Radiobutton(
                self,
                text=option,
                value=option,
                variable=self.choice,
                command=lambda: next_button.state(["!disabled"]),
            ).pack(anchor="w", pady=2)

        buttons.pack(fill="x", pady=(24, 0))
        ttk.Button(buttons, text="Vorige", command=self.back).pack(side="left")
        next_button.pack(side="right")

    def show_result(self) -> None:
        ttk.Label(self, text="Jouw top 3", font=TITLE_FONT).pack(pady=(0, 16))
        for rank, (hobby, points) in enumerate(top_n(self.hobbies, self.answers), start=1):
            box = ttk.LabelFrame(self, text=f"{rank}. {hobby['hobby']}", padding=8)
            box.pack(fill="x", pady=4)
            ttk.Label(box, text=f"Score: {points} van {MAX_SCORE}").pack(anchor="w")
            ttk.Label(
                box,
                text=(
                    f"Instap: {hobby['instapniveau']} | Kosten: {hobby['kosten']} | "
                    f"{hobby['binnen_buiten']} | {hobby['activiteitsniveau']} | "
                    f"{hobby['groep_alleen']}"
                ),
                wraplength=480,
            ).pack(anchor="w")
            ttk.Label(
                box,
                text=(
                    f"{hobby['categorie']} | tijd: {hobby['tijdsinvestering']} | "
                    f"{hobby['locatie']} | {hobby['doel']} | {hobby['digitaal']}"
                ),
                wraplength=480,
            ).pack(anchor="w")
            ttk.Label(box, text=f"Nodig: {hobby['benodigdheden']}", wraplength=420).pack(anchor="w")
        ttk.Button(self, text="Opnieuw", command=self.restart).pack(pady=(16, 0))


def run_gui(csv_path: str | Path = DEFAULT_CSV) -> None:
    root = tk.Tk()
    root.title("Get a hobby")
    root.geometry("560x700")
    HobbyApp(root, load_hobbies(csv_path))
    root.mainloop()
