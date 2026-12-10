# API_KEY = "JxE2vV4YTIvykxP2IyXXm6YKHfdL3HZ0E7jzTjeV"

"""Trivia Blast - colourful desktop edition.
Install: py -m pip install requests
Get a key at https://api-ninjas.com/ and paste it into the app.
"""
import random
import threading
import tkinter as tk
from tkinter import messagebox
import requests

API_URL = "https://api.api-ninjas.com/v1/trivia"

BG, PANEL, TILE = "#11132B", "#1D2142", "#292F59"
WHITE, MUTED = "#FFFFFF", "#B8BEDD"
PINK, PURPLE, BLUE = "#FF4FA3", "#956BFF", "#42C8F5"
GREEN, YELLOW, RED = "#35D39A", "#FFD166", "#FF647C"
LETTERS = "ABCD"

DECOYS = {
    "sciencenature": ["Oxygen", "Carbon dioxide", "Jupiter", "Mars", "Gravity", "The Moon", "Nitrogen"],
    "geography": ["Australia", "Brazil", "Tokyo", "Africa", "Canada", "The Nile", "New Zealand"],
    "historyholidays": ["Ancient Egypt", "The Roman Empire", "Julius Caesar", "The Middle Ages", "The Renaissance"],
    "entertainment": ["Harry Potter", "The Lion King", "Pixar", "Sherlock Holmes", "Star Wars", "Disney"],
    "music": ["The piano", "The Beatles", "A guitar", "Mozart", "A violin", "Jazz", "Drums"],
    "fooddrink": ["Pizza", "Sushi", "Jollof rice", "Pasta", "Chocolate", "Mango", "Coffee"],
    "sportsleisure": ["Football", "Basketball", "Tennis", "Swimming", "Cricket", "Golf", "Rugby"],
    "artliterature": ["William Shakespeare", "Charles Dickens", "Mona Lisa", "Pablo Picasso", "Jane Austen"],
    "mathematics": ["12", "100", "Pi", "A triangle", "Zero", "A fraction", "360 degrees"],
    "general": ["The Pacific Ocean", "The Moon", "Australia", "A triangle", "The piano", "Jupiter"],
}
GENERAL = ["The Pacific Ocean", "Jupiter", "William Shakespeare", "The Great Wall of China",
           "A violin", "The Amazon River", "The Moon", "Leonardo da Vinci", "A kangaroo"]

def make_choices(answer, category):
    pool = DECOYS.get(category, []) + GENERAL
    pool = list(dict.fromkeys(x for x in pool if x.casefold() != answer.casefold()))
    wrong = random.sample(pool, 3)
    choices = wrong + [answer]
    random.shuffle(choices)
    return choices

class TriviaBlast:
    def __init__(self, root):
        self.root = root
        root.title("Trivia Blast | Colour Edition")
        root.geometry("940x720")
        root.minsize(760, 620)
        root.configure(bg=BG)
        self.key = tk.StringVar()
        self.score = 0
        self.total = 0
        self.number = 0
        self.question = None
        self.choices = []
        self.loading = False
        self.answered = False
        self.build()
        self.set_ready()

    def build(self):
        outer = tk.Frame(self.root, bg=BG, padx=28, pady=22)
        outer.pack(fill="both", expand=True)

        header = tk.Frame(outer, bg=BG)
        header.pack(fill="x")
        left = tk.Frame(header, bg=BG)
        left.pack(side="left", fill="x", expand=True)
        tk.Label(left, text="✦ TRIVIA BLAST", bg=BG, fg=WHITE,
                 font=("Arial", 27, "bold")).pack(anchor="w")
        tk.Label(left, text="THE COLOURFUL MULTIPLE-CHOICE CHALLENGE",
                 bg=BG, fg=BLUE, font=("Arial", 9, "bold")).pack(anchor="w")
        scorebox = tk.Frame(header, bg=PANEL, padx=20, pady=8)
        scorebox.pack(side="right")
        tk.Label(scorebox, text="YOUR SCORE", bg=PANEL, fg=MUTED,
                 font=("Arial", 8, "bold")).pack()
        self.score_label = tk.Label(scorebox, text="0", bg=PANEL, fg=YELLOW,
                                    font=("Arial", 25, "bold"))
        self.score_label.pack()

        stripe = tk.Frame(outer, bg=BG)
        stripe.pack(fill="x", pady=18)
        for color in (PINK, PURPLE, BLUE, GREEN, YELLOW):
            tk.Frame(stripe, bg=color, height=5).pack(side="left", fill="x", expand=True, padx=2)

        keybox = tk.Frame(outer, bg=PANEL, padx=14, pady=12)
        keybox.pack(fill="x", pady=(0, 15))
        tk.Label(keybox, text="API KEY", bg=PANEL, fg=YELLOW,
                 font=("Arial", 9, "bold")).pack(side="left", padx=(0, 12))
        self.key_entry = tk.Entry(keybox, textvariable=self.key, show="•", width=42,
                                  bg=TILE, fg=WHITE, insertbackground=WHITE,
                                  relief="flat", font=("Arial", 11))
        self.key_entry.pack(side="left", ipady=7)
        self.show_key = tk.Button(keybox, text="Show", command=self.toggle_key,
                                  bg=TILE, fg=WHITE, relief="flat", cursor="hand2")
        self.show_key.pack(side="left", padx=8)
        tk.Label(keybox, text="Not saved after closing", bg=PANEL, fg=MUTED,
                 font=("Arial", 8)).pack(side="right")

        info = tk.Frame(outer, bg=BG)
        info.pack(fill="x", pady=(0, 12))
        self.count_label = tk.Label(info, text="QUESTION 0", bg=BG, fg=PINK,
                                    font=("Arial", 10, "bold"))
        self.count_label.pack(side="left")
        self.category_label = tk.Label(info, text="CATEGORY: READY",
                                       bg=BG, fg=BLUE, font=("Arial", 10, "bold"))
        self.category_label.pack(side="right")

        card = tk.Frame(outer, bg=PANEL, padx=26, pady=24,
                        highlightthickness=1, highlightbackground="#343B70")
        card.pack(fill="both", expand=True)
        self.status = tk.Label(card, text="WELCOME TO THE QUIZ ZONE",
                               bg=PANEL, fg=GREEN, font=("Arial", 10, "bold"))
        self.status.pack(anchor="w")
        self.prompt = tk.Label(card, text="Ready to test your brain?",
                               bg=PANEL, fg=WHITE, font=("Arial", 22, "bold"),
                               justify="left", anchor="w", wraplength=800)
        self.prompt.pack(fill="x", pady=(15, 22))
        self.answers = []
        for i, color in enumerate((PINK, PURPLE, BLUE, GREEN)):
            b = tk.Button(card, text=f"{LETTERS[i]}    Waiting for a question...",
                          command=lambda n=i: self.answer(n), bg=TILE, fg=WHITE,
                          activebackground=color, activeforeground=WHITE,
                          disabledforeground="#C8CBE0", relief="flat", bd=0,
                          cursor="hand2", font=("Arial", 12, "bold"),
                          anchor="w", justify="left", padx=18, pady=13,
                          wraplength=760)
            b.pack(fill="x", pady=5)
            self.answers.append(b)
        self.feedback = tk.Label(card, text="Enter your API key, then press START QUIZ.",
                                 bg=PANEL, fg=MUTED, font=("Arial", 10),
                                 justify="left", wraplength=800)
        self.feedback.pack(anchor="w", pady=(14, 0))

        controls = tk.Frame(outer, bg=BG)
        controls.pack(fill="x", pady=(15, 0))
        self.start_btn = tk.Button(controls, text="▶  START QUIZ", command=self.start,
                                   bg=PINK, fg=WHITE, activebackground="#E63D8C",
                                   relief="flat", cursor="hand2", font=("Arial", 11, "bold"),
                                   padx=22, pady=12)
        self.start_btn.pack(side="left")
        self.next_btn = tk.Button(controls, text="NEXT QUESTION  →", command=self.fetch,
                                  bg=PURPLE, fg=WHITE, activebackground="#8055E8",
                                  relief="flat", cursor="hand2", font=("Arial", 11, "bold"),
                                  padx=20, pady=12, state="disabled")
        self.next_btn.pack(side="left", padx=10)
        tk.Button(controls, text="QUIT", command=self.quit, bg=TILE, fg=WHITE,
                  activebackground=RED, relief="flat", cursor="hand2",
                  font=("Arial", 10, "bold"), padx=20, pady=12).pack(side="right")
        tk.Label(outer, text="POWERED BY API NINJAS  •  THINK FAST, HAVE FUN!",
                 bg=BG, fg="#777FAE", font=("Arial", 8, "bold")).pack(pady=(13, 0))

    def toggle_key(self):
        hidden = self.key_entry.cget("show") != ""
        self.key_entry.config(show="" if hidden else "•")
        self.show_key.config(text="Hide" if hidden else "Show")

    def set_ready(self):
        for b in self.answers:
            b.config(state="disabled")
        self.feedback.config(text="Paste your API Ninjas key above and click START QUIZ. "
                                  "Your key stays in this app session only.")

    def start(self):
        if not self.key.get().strip():
            messagebox.showwarning("API key needed", "Paste your API Ninjas key into the box first.")
            self.key_entry.focus_set()
            return
        self.score = self.total = self.number = 0
        self.score_label.config(text="0")
        self.start_btn.config(state="disabled")
        self.fetch()

    def fetch(self):
        if self.loading:
            return
        key = self.key.get().strip()
        if not key:
            messagebox.showwarning("API key needed", "Please enter your API key.")
            return
        self.loading = True
        self.answered = False
        self.next_btn.config(state="disabled")
        self.start_btn.config(state="disabled")
        for b in self.answers:
            b.config(state="disabled", text="Loading...", bg=TILE)
        self.status.config(text="✦ FINDING A QUESTION...", fg=YELLOW)
        self.prompt.config(text="Loading a fresh trivia question...")
        self.feedback.config(text="Connecting to API Ninjas...")
        threading.Thread(target=self.fetch_worker, args=(key,), daemon=True).start()

    def fetch_worker(self, key):
        result = None
        error = "Unknown error"
        for attempt in range(3):
            try:
                r = requests.get(API_URL, headers={"X-Api-Key": key}, timeout=15)
                if r.status_code != 200:
                    try:
                        details = r.json()
                    except ValueError:
                        details = r.text
                    raise RuntimeError(f"{r.status_code}: {details}")
                data = r.json()
                if not isinstance(data, list) or not data:
                    raise RuntimeError("The API returned no question.")
                item = data[0]
                if not item.get("question") or not item.get("answer"):
                    raise RuntimeError("The API response was missing the question or answer.")
                result = {"question": str(item["question"]),
                          "answer": str(item["answer"]),
                          "category": str(item.get("category", "general")).lower()}
                break
            except (requests.RequestException, ValueError, RuntimeError) as exc:
                error = str(exc)
                if "Invalid API Key" in error:
                    break
        self.root.after(0, lambda: self.finish_fetch(result, error))

    def finish_fetch(self, result, error):
        self.loading = False
        if result is None:
            self.status.config(text="COULDN'T LOAD A QUESTION", fg=RED)
            self.prompt.config(text="Let's check your API key or connection.")
            self.feedback.config(text=f"API error: {error}\n\nCheck that your key is copied correctly and is active.")
            self.start_btn.config(text="↻ TRY AGAIN", state="normal")
            return
        self.question = result
        self.choices = make_choices(result["answer"], result["category"])
        self.number += 1
        self.count_label.config(text=f"QUESTION {self.number}")
        self.category_label.config(text=f"CATEGORY: {result['category'].replace('_', ' ').upper()}")
        self.status.config(text="✦ CHOOSE THE CORRECT ANSWER", fg=GREEN)
        self.prompt.config(text=result["question"])
        for i, choice in enumerate(self.choices):
            self.answers[i].config(text=f"{LETTERS[i]}    {choice}", state="normal", bg=TILE)
        self.feedback.config(text="Pick A, B, C or D. Good luck!", fg=MUTED)
        self.start_btn.config(text="↻ RESTART", state="normal")
        self.next_btn.config(state="disabled")

    def answer(self, index):
        if self.answered or not self.question:
            return
        self.answered = True
        self.total += 1
        selected = self.choices[index]
        correct = self.question["answer"]
        for b in self.answers:
            b.config(state="disabled")
        if selected.casefold() == correct.casefold():
            self.score += 1
            self.status.config(text="★ CORRECT! GREAT JOB!", fg=GREEN)
            self.feedback.config(text=f"That's right! The answer is {correct}.", fg=GREEN)
            self.answers[index].config(bg=GREEN)
        else:
            self.status.config(text="✦ NOT QUITE — KEEP GOING!", fg=YELLOW)
            self.feedback.config(text=f"The correct answer was: {correct}", fg=YELLOW)
            self.answers[index].config(bg=RED)
            for i, choice in enumerate(self.choices):
                if choice.casefold() == correct.casefold():
                    self.answers[i].config(bg=GREEN)
        self.score_label.config(text=str(self.score))
        self.next_btn.config(state="normal")

    def quit(self):
        if messagebox.askyesno("Quit Trivia Blast", "Are you sure you want to close the game?"):
            self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = TriviaBlast(root)
    root.mainloop()
