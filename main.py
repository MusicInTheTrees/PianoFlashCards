import tkinter as tk
from tkinter import ttk
import random

class PianoFlashcardApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Piano Note Flashcards")

        # Default settings
        self.interval = 3000
        self.sharp_symbol = "#"
        self.display_mode = "Letter"  # Letter, Treble, Bass

        self.base_notes = [
            "C", "C#", "D", "D#", "E",
            "F", "F#", "G", "G#", "A", "A#", "B"
        ]

        self.treble_positions = {
            "C": -2, "C#": -2,
            "D": -1, "D#": -1,
            "E": 0,
            "F": 1, "F#": 1,
            "G": 2, "G#": 2,
            "A": 3, "A#": 3,
            "B": 4
        }

        self.bass_positions = {
            "C": 3, "C#": 3,
            "D": 4, "D#": 4,
            "E": 5,
            "F": 6, "F#": 6,
            "G": 7, "G#": 7,
            "A": 8, "A#": 8,
            "B": 9
        }

        self.current_note = None
        self.timer_id = None

        self.create_main_frame()
        self.create_settings_frame()

        self.show_main()
        self.next_flashcard()

    # ---------------- UI ----------------

    def create_main_frame(self):
        self.main_frame = tk.Frame(self.root)

        self.note_canvas = tk.Canvas(self.main_frame, width=400, height=250)
        self.note_canvas.pack(pady=20)

        entry_frame = tk.Frame(self.main_frame)
        entry_frame.pack()

        self.answer_entry = tk.Entry(entry_frame, font=("Arial", 18))
        self.answer_entry.pack(side=tk.LEFT, padx=5)
        self.answer_entry.bind("<Return>", self.check_answer)

        self.submit_button = tk.Button(entry_frame, text="Submit", command=self.check_answer)
        self.submit_button.pack(side=tk.LEFT)

        self.feedback_label = tk.Label(self.main_frame, text="", font=("Arial", 20))
        self.feedback_label.pack(pady=10)

        self.keyboard_canvas = tk.Canvas(self.main_frame, width=420, height=150)
        self.keyboard_canvas.pack(pady=20)

        self.settings_button = tk.Button(self.main_frame, text="Settings", command=self.show_settings)
        self.settings_button.pack(pady=10)

    def create_settings_frame(self):
        self.settings_frame = tk.Frame(self.root)

        tk.Label(self.settings_frame, text="Time Interval (seconds):").pack(pady=5)
        self.interval_entry = tk.Entry(self.settings_frame)
        self.interval_entry.insert(0, str(self.interval // 1000))
        self.interval_entry.pack()

        tk.Label(self.settings_frame, text="Sharp Symbol:").pack(pady=5)
        self.sharp_entry = tk.Entry(self.settings_frame)
        self.sharp_entry.insert(0, self.sharp_symbol)
        self.sharp_entry.pack()

        tk.Label(self.settings_frame, text="Display Mode:").pack(pady=5)
        self.display_mode_var = tk.StringVar(value=self.display_mode)

        ttk.Radiobutton(self.settings_frame, text="Letter",
                        variable=self.display_mode_var,
                        value="Letter").pack()
        ttk.Radiobutton(self.settings_frame, text="Treble Clef",
                        variable=self.display_mode_var,
                        value="Treble").pack()
        ttk.Radiobutton(self.settings_frame, text="Bass Clef",
                        variable=self.display_mode_var,
                        value="Bass").pack()

        tk.Button(self.settings_frame, text="Save", command=self.save_settings).pack(pady=10)
        tk.Button(self.settings_frame, text="Back", command=self.show_main).pack()

    # ---------------- VIEW SWITCHING ----------------

    def show_main(self):
        self.settings_frame.pack_forget()
        self.main_frame.pack()
        self.schedule_next()

    def show_settings(self):
        self.main_frame.pack_forget()
        self.settings_frame.pack()
        if self.timer_id:
            self.root.after_cancel(self.timer_id)

    # ---------------- FLASHCARD LOGIC ----------------

    def schedule_next(self):
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
        self.timer_id = self.root.after(self.interval, self.time_up)

    def next_flashcard(self):
        self.current_note = random.choice(self.base_notes)
        self.answer_entry.delete(0, tk.END)
        self.feedback_label.config(text="")
        self.draw_note(show_letter=False)
        self.draw_keyboard()
        self.schedule_next()

    def time_up(self):
        self.show_correct(auto=True)
        self.root.after(1200, self.next_flashcard)

    def check_answer(self, event=None):
        user_input = self.answer_entry.get().strip()
        correct_note = self.format_note(self.current_note)

        correct = user_input.lower() == correct_note.lower()

        if self.timer_id:
            self.root.after_cancel(self.timer_id)

        self.show_correct(correct=correct)
        self.root.after(1200, self.next_flashcard)

    def show_correct(self, correct=False, auto=False):
        color = "green" if (correct or auto) else "red"
        self.draw_note(color=color, show_letter=True)
        self.highlight_key()

        if auto:
            self.feedback_label.config(text="Time's up!")
        elif correct:
            self.feedback_label.config(text="Correct!")
        else:
            self.feedback_label.config(text="Incorrect!")

    # ---------------- NOTE DRAWING ----------------

    def draw_note(self, color="black", show_letter=False):
        self.note_canvas.delete("all")

        display_note = self.format_note(self.current_note)

        if self.display_mode == "Letter":
            self.note_canvas.create_text(200, 100,
                                         text=display_note,
                                         font=("Arial", 48),
                                         fill=color)
            return

        spacing = 15
        top = 60

        for i in range(5):
            y = top + i * spacing
            self.note_canvas.create_line(50, y, 350, y, width=2)

        clef_symbol = "𝄞" if self.display_mode == "Treble" else "𝄢"
        self.note_canvas.create_text(70, top + 2 * spacing,
                                     text=clef_symbol,
                                     font=("Arial", 40))

        positions = self.treble_positions if self.display_mode == "Treble" else self.bass_positions
        step = positions[self.current_note]
        y_note = top + 4 * spacing - step * (spacing / 2)

        self.note_canvas.create_oval(180, y_note - 7,
                                     200, y_note + 7,
                                     fill=color)

        if "#" in self.current_note:
            self.note_canvas.create_text(165, y_note,
                                         text=self.sharp_symbol,
                                         font=("Arial", 18),
                                         fill=color)

        # NEW: Show letter when answer revealed
        if show_letter:
            self.note_canvas.create_text(200, 200,
                                         text=display_note,
                                         font=("Arial", 28),
                                         fill=color)

    def format_note(self, note):
        if "#" in note:
            return note.replace("#", self.sharp_symbol)
        return note

    # ---------------- KEYBOARD ----------------

    def draw_keyboard(self):
        self.keyboard_canvas.delete("all")
        self.white_keys = []
        self.black_keys = []

        white_notes = ["C", "D", "E", "F", "G", "A", "B"]
        key_width = 60
        key_height = 120

        for i, note in enumerate(white_notes):
            x = i * key_width
            rect = self.keyboard_canvas.create_rectangle(
                x, 0, x + key_width, key_height,
                fill="white", outline="black"
            )
            self.white_keys.append((note, rect))

        black_positions = {
            "C#": 0.7,
            "D#": 1.7,
            "F#": 3.7,
            "G#": 4.7,
            "A#": 5.7
        }

        for note, pos in black_positions.items():
            x = pos * key_width
            rect = self.keyboard_canvas.create_rectangle(
                x, 0, x + key_width * 0.6, key_height * 0.6,
                fill="black", outline="black"
            )
            self.black_keys.append((note, rect))

    def highlight_key(self):
        for note, rect in self.white_keys:
            if note == self.current_note:
                self.keyboard_canvas.itemconfig(rect, fill="green")

        for note, rect in self.black_keys:
            if note == self.current_note:
                self.keyboard_canvas.itemconfig(rect, fill="green")

    # ---------------- SETTINGS ----------------

    def save_settings(self):
        try:
            interval_sec = float(self.interval_entry.get())
            self.interval = int(interval_sec * 1000)
        except ValueError:
            pass

        self.sharp_symbol = self.sharp_entry.get() or "#"
        self.display_mode = self.display_mode_var.get()

        self.show_main()

# ---------------- RUN ----------------

if __name__ == "__main__":
    root = tk.Tk()
    app = PianoFlashcardApp(root)
    root.mainloop()