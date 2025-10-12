import tkinter as tk
from tkinter import messagebox
import random
import os
import json
from pathlib import Path
from typing import Dict, List, Optional


# ---------------- CONFIGURATION ----------------
class Config:
    """Game configuration constants"""
    DATA_DIR = Path("user_data")
    WORDS_FILE = Path("words.txt")
    
    # Color scheme
    DARK_BG = "#2E3440"
    LIGHT_TEXT = "#ECEFF4"
    ACCENT1 = "#88C0D0"
    ACCENT2 = "#81A1C1"
    ACCENT3 = "#A3BE8C"
    ACCENT4 = "#B48EAD"
    WARN = "#D08770"
    SCORE = "#EBCB8B"
    ENTRY_BG = "#3B4252"
    
    # Difficulty settings
    DIFFICULTY_LEVELS = {
        "easy": {"attempts": 10, "points": 1},
        "medium": {"attempts": 7, "points": 2},
        "hard": {"attempts": 5, "points": 3}
    }


# ---------------- DATA MANAGER ----------------
class DataManager:
    """Handles all file I/O operations"""
    
    def __init__(self):
        Config.DATA_DIR.mkdir(exist_ok=True)
    
    def get_user_data(self, username: str) -> Dict:
        """Load user data from JSON file"""
        file_path = Config.DATA_DIR / f"{username.lower()}_data.json"
        if file_path.exists():
            try:
                with open(file_path, "r") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {"high_score": 0, "games_played": 0, "total_wins": 0}
        return {"high_score": 0, "games_played": 0, "total_wins": 0}
    
    def save_user_data(self, username: str, data: Dict):
        """Save user data to JSON file"""
        file_path = Config.DATA_DIR / f"{username.lower()}_data.json"
        try:
            with open(file_path, "w") as f:
                json.dump(data, f, indent=2)
        except IOError as e:
            print(f"Error saving user data: {e}")
    
    def load_words(self) -> Dict[str, List[str]]:
        """Load word categories from file"""
        if not Config.WORDS_FILE.exists():
            # Create default words file if it doesn't exist
            self._create_default_words()
        
        categories = {}
        try:
            with open(Config.WORDS_FILE, "r") as f:
                for line in f:
                    line = line.strip()
                    if ":" in line and line:
                        cat, words = line.split(":", 1)
                        categories[cat.strip()] = [
                            w.strip().lower() for w in words.split(",") if w.strip()
                        ]
        except IOError as e:
            print(f"Error loading words: {e}")
            return self._get_fallback_words()
        
        return categories if categories else self._get_fallback_words()
    
    def _create_default_words(self):
        """Create a default words.txt file"""
        default_content = """Animals: cat, dog, elephant, tiger, lion, bear, wolf, fox, rabbit, eagle
Fruits: apple, banana, orange, grape, mango, pear, peach, cherry, melon, berry
Colors: red, blue, green, yellow, purple, orange, pink, black, white, brown
Countries: india, america, france, japan, brazil, canada, mexico, italy, spain, china
Sports: soccer, tennis, cricket, hockey, boxing, swimming, running, cycling, golf, rugby"""
        
        try:
            with open(Config.WORDS_FILE, "w") as f:
                f.write(default_content)
        except IOError as e:
            print(f"Error creating default words file: {e}")
    
    def _get_fallback_words(self) -> Dict[str, List[str]]:
        """Fallback words if file loading fails"""
        return {
            "Animals": ["cat", "dog", "elephant", "tiger", "lion"],
            "Fruits": ["apple", "banana", "orange", "grape", "mango"],
            "Colors": ["red", "blue", "green", "yellow", "purple"]
        }


# ---------------- CUSTOM ROUNDED BUTTON ----------------
class RoundedButton(tk.Canvas):
    """Custom rounded button widget"""
    
    def __init__(self, parent, text, bg="#88C0D0", fg="#2E3440", 
                 command=None, radius=20, width=120, height=40, **kwargs):
        super().__init__(parent, width=width, height=height, 
                        bg=parent["bg"], highlightthickness=0, **kwargs)
        self.command = command
        self.radius = radius
        self.bg_color = bg
        self.hover_color = "#81A1C1"
        self.fg_color = fg
        self.text = text
        self.enabled = True
        
        self.draw_button()
        self.bind_events()
    
    def draw_button(self):
        """Draw the rounded rectangle button"""
        w, h = self.winfo_reqwidth(), self.winfo_reqheight()
        x0, y0, x1, y1 = 2, 2, w - 2, h - 2
        r = self.radius
        
        # Create rounded rectangle
        self.create_arc(x0, y0, x0 + r*2, y0 + r*2, start=90, extent=90, 
                       style="pieslice", fill=self.bg_color, outline="", tags="bg_rect")
        self.create_arc(x1 - r*2, y0, x1, y0 + r*2, start=0, extent=90, 
                       style="pieslice", fill=self.bg_color, outline="", tags="bg_rect")
        self.create_arc(x0, y1 - r*2, x0 + r*2, y1, start=180, extent=90, 
                       style="pieslice", fill=self.bg_color, outline="", tags="bg_rect")
        self.create_arc(x1 - r*2, y1 - r*2, x1, y1, start=270, extent=90, 
                       style="pieslice", fill=self.bg_color, outline="", tags="bg_rect")
        self.create_rectangle(x0 + r, y0, x1 - r, y1, fill=self.bg_color, 
                            outline="", tags="bg_rect")
        self.create_rectangle(x0, y0 + r, x1, y1 - r, fill=self.bg_color, 
                            outline="", tags="bg_rect")
        
        # Create text
        self.create_text(x1//2, y1//2, text=self.text, fill=self.fg_color, 
                        font=("Helvetica", 12, "bold"), tags="text")
    
    def bind_events(self):
        """Bind mouse events"""
        self.bind("<Button-1>", self._on_click)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
    
    def _on_click(self, event):
        """Handle click event"""
        if self.enabled and self.command:
            self.command()
    
    def _on_enter(self, event):
        """Handle mouse enter"""
        if self.enabled:
            self.itemconfig("bg_rect", fill=self.hover_color)
    
    def _on_leave(self, event):
        """Handle mouse leave"""
        if self.enabled:
            self.itemconfig("bg_rect", fill=self.bg_color)
    
    def set_enabled(self, enabled: bool):
        """Enable or disable the button"""
        self.enabled = enabled
        color = self.bg_color if enabled else "#4C566A"
        self.itemconfig("bg_rect", fill=color)


# ---------------- MAIN GAME CLASS ----------------
class WordGuessGame:
    """Main game logic and UI management"""
    
    def __init__(self, master):
        self.master = master
        self.master.title("Word Guessing Game 🎮")
        self.master.geometry("700x550")
        self.master.configure(bg=Config.DARK_BG)
        self.master.resizable(False, False)
        
        # Center window
        self._center_window()
        
        # Initialize managers
        self.data_manager = DataManager()
        self.categories = self.data_manager.load_words()
        
        # Game state
        self.username = ""
        self.user_data = {}
        self.score = 0
        self.difficulty = "medium"
        self.current_word = ""
        self.current_category = ""
        self.guessed_letters = []
        self.used_letters = set()
        self.attempts = 0
        self.hint_used = False
        
        # Start with name screen
        self.setup_name_screen()
    
    def _center_window(self):
        """Center the window on screen"""
        self.master.update_idletasks()
        width = self.master.winfo_width()
        height = self.master.winfo_height()
        x = (self.master.winfo_screenwidth() // 2) - (width // 2)
        y = (self.master.winfo_screenheight() // 2) - (height // 2)
        self.master.geometry(f'{width}x{height}+{x}+{y}')
    
    # ---------------- NAME SCREEN ----------------
    def setup_name_screen(self):
        """Display username entry screen"""
        self.clear_screen()
        
        tk.Label(
            self.master, text="🎮 Word Guessing Game", 
            font=("Helvetica", 28, "bold"),
            fg=Config.LIGHT_TEXT, bg=Config.DARK_BG
        ).pack(pady=30)
        
        tk.Label(
            self.master, text="Enter your name to begin:", 
            font=("Helvetica", 14),
            fg=Config.LIGHT_TEXT, bg=Config.DARK_BG
        ).pack(pady=15)
        
        self.name_entry = tk.Entry(
            self.master, font=("Helvetica", 16), width=25,
            bg=Config.ENTRY_BG, fg=Config.LIGHT_TEXT, 
            insertbackground=Config.LIGHT_TEXT,
            justify="center"
        )
        self.name_entry.pack(pady=10)
        self.name_entry.focus()
        self.name_entry.bind("<Return>", lambda e: self.submit_name())
        
        RoundedButton(
            self.master, "Start Game", 
            bg=Config.ACCENT1, fg=Config.DARK_BG, 
            command=self.submit_name, width=140, height=45
        ).pack(pady=20)
        
        self.info_label = tk.Label(
            self.master, text="", font=("Helvetica", 12, "bold"),
            fg=Config.WARN, bg=Config.DARK_BG
        )
        self.info_label.pack(pady=10)
    
    def submit_name(self):
        """Process username submission"""
        name = self.name_entry.get().strip()
        if not name:
            self.info_label.config(text="⚠️ Please enter your name!")
            self.name_entry.focus()
            return
        
        if len(name) < 2:
            self.info_label.config(text="⚠️ Name must be at least 2 characters!")
            self.name_entry.focus()
            return
        
        self.username = name
        self.user_data = self.data_manager.get_user_data(self.username)
        self.setup_difficulty_screen()
    
    # ---------------- DIFFICULTY SCREEN ----------------
    def setup_difficulty_screen(self):
        """Display difficulty selection screen"""
        self.clear_screen()
        
        # Welcome message
        tk.Label(
            self.master, text=f"Welcome back, {self.username}! 👋", 
            font=("Helvetica", 22, "bold"),
            fg=Config.LIGHT_TEXT, bg=Config.DARK_BG
        ).pack(pady=20)
        
        # Stats display
        stats_text = (
            f"High Score: {self.user_data['high_score']} | "
            f"Games Played: {self.user_data['games_played']} | "
            f"Wins: {self.user_data['total_wins']}"
        )
        tk.Label(
            self.master, text=stats_text, 
            font=("Helvetica", 12),
            fg=Config.ACCENT2, bg=Config.DARK_BG
        ).pack(pady=5)
        
        tk.Label(
            self.master, text="Choose your difficulty:", 
            font=("Helvetica", 16, "bold"),
            fg=Config.LIGHT_TEXT, bg=Config.DARK_BG
        ).pack(pady=25)
        
        # Difficulty buttons
        diff_frame = tk.Frame(self.master, bg=Config.DARK_BG)
        diff_frame.pack(pady=15)
        
        difficulties = [
            ("Easy", "easy", Config.ACCENT3, "10 attempts"),
            ("Medium", "medium", Config.ACCENT1, "7 attempts"),
            ("Hard", "hard", Config.WARN, "5 attempts")
        ]
        
        for text, level, color, desc in difficulties:
            btn_frame = tk.Frame(diff_frame, bg=Config.DARK_BG)
            btn_frame.pack(side="left", padx=10)
            
            RoundedButton(
                btn_frame, text, bg=color, fg=Config.DARK_BG,
                command=lambda l=level: self.start_game(l),
                width=130, height=50
            ).pack()
            
            tk.Label(
                btn_frame, text=desc, font=("Helvetica", 10),
                fg=Config.ACCENT2, bg=Config.DARK_BG
            ).pack(pady=5)
    
    # ---------------- START GAME ----------------
    def start_game(self, difficulty: str):
        """Initialize a new game with selected difficulty"""
        self.difficulty = difficulty
        self.attempts = Config.DIFFICULTY_LEVELS[difficulty]["attempts"]
        self.score = 0
        self.start_round()
    
    def start_round(self):
        """Start a new round with a random word"""
        if not self.categories:
            messagebox.showerror("Error", "No word categories available!")
            self.setup_difficulty_screen()
            return
        
        self.current_category = random.choice(list(self.categories.keys()))
        self.current_word = random.choice(self.categories[self.current_category])
        self.guessed_letters = ["_"] * len(self.current_word)
        self.used_letters = set()
        self.hint_used = False
        
        self.setup_game_screen()
    
    # ---------------- GAME SCREEN ----------------
    def setup_game_screen(self):
        """Display main game interface"""
        self.clear_screen()
        
        # Header with category
        header_frame = tk.Frame(self.master, bg=Config.DARK_BG)
        header_frame.pack(pady=10)
        
        tk.Label(
            header_frame, text=f"Category: ", 
            font=("Helvetica", 16, "bold"),
            fg=Config.ACCENT2, bg=Config.DARK_BG
        ).pack(side="left")
        
        tk.Label(
            header_frame, text=self.current_category, 
            font=("Helvetica", 16, "bold"),
            fg=Config.ACCENT1, bg=Config.DARK_BG
        ).pack(side="left")
        
        # Word display
        self.word_var = tk.StringVar(value=" ".join(self.guessed_letters))
        tk.Label(
            self.master, textvariable=self.word_var, 
            font=("Courier", 32, "bold"),
            fg=Config.LIGHT_TEXT, bg=Config.DARK_BG,
            height=2
        ).pack(pady=10)
        
        # Stats frame
        stats_frame = tk.Frame(self.master, bg=Config.DARK_BG)
        stats_frame.pack(pady=10)
        
        self.attempts_var = tk.StringVar(value=f"❤️ {self.attempts}")
        tk.Label(
            stats_frame, textvariable=self.attempts_var, 
            font=("Helvetica", 16, "bold"),
            fg=Config.WARN, bg=Config.DARK_BG
        ).pack(side="left", padx=20)
        
        self.score_var = tk.StringVar(
            value=f"⭐ {self.score} | 🏆 {self.user_data['high_score']}"
        )
        tk.Label(
            stats_frame, textvariable=self.score_var, 
            font=("Helvetica", 16, "bold"),
            fg=Config.SCORE, bg=Config.DARK_BG
        ).pack(side="left", padx=20)
        
        # Used letters
        self.used_var = tk.StringVar(value="Used: None")
        tk.Label(
            self.master, textvariable=self.used_var, 
            font=("Helvetica", 13),
            fg=Config.ACCENT2, bg=Config.DARK_BG
        ).pack(pady=10)
        
        # Input frame
        input_frame = tk.Frame(self.master, bg=Config.DARK_BG)
        input_frame.pack(pady=15)
        
        self.guess_entry = tk.Entry(
            input_frame, font=("Helvetica", 16), width=20,
            bg=Config.ENTRY_BG, fg=Config.LIGHT_TEXT, 
            insertbackground=Config.LIGHT_TEXT,
            justify="center"
        )
        self.guess_entry.pack(side="left", padx=5)
        self.guess_entry.focus()
        self.guess_entry.bind("<Return>", lambda e: self.make_guess())
        
        self.guess_btn = RoundedButton(
            input_frame, "Guess", bg=Config.ACCENT3, fg=Config.DARK_BG,
            command=self.make_guess, width=100
        )
        self.guess_btn.pack(side="left", padx=5)
        
        self.hint_btn = RoundedButton(
            input_frame, "💡 Hint", bg=Config.ACCENT4, fg=Config.DARK_BG,
            command=self.use_hint, width=100
        )
        self.hint_btn.pack(side="left", padx=5)
        
        # Info label
        self.info_label = tk.Label(
            self.master, text="", font=("Helvetica", 13, "bold"),
            fg=Config.WARN, bg=Config.DARK_BG, wraplength=600
        )
        self.info_label.pack(pady=15)
        
        # Instructions
        tk.Label(
            self.master, 
            text="Type a letter or the full word, then press Enter or click Guess",
            font=("Helvetica", 10, "italic"),
            fg=Config.ACCENT2, bg=Config.DARK_BG
        ).pack(pady=5)
    
    # ---------------- GAME LOGIC ----------------
    def make_guess(self):
        """Process player's guess"""
        guess = self.guess_entry.get().strip().lower()
        self.guess_entry.delete(0, "end")
        self.info_label.config(text="")
        
        if not guess:
            return
        
        # Check if full word guess
        if len(guess) > 1:
            if guess == self.current_word:
                self.handle_win()
            else:
                self.attempts -= 1
                self.info_label.config(text=f"❌ '{guess}' is not the word!")
                self.update_display()
                if self.attempts <= 0:
                    self.handle_loss()
            return
        
        # Single letter guess
        if not guess.isalpha():
            self.info_label.config(text="⚠️ Please enter a letter or the full word")
            return
        
        if guess in self.used_letters:
            self.info_label.config(text=f"⚠️ You already tried '{guess}'!")
            return
        
        self.used_letters.add(guess)
        
        if guess in self.current_word:
            # Correct guess
            for i, letter in enumerate(self.current_word):
                if letter == guess:
                    self.guessed_letters[i] = letter
            self.info_label.config(text=f"✅ Good! '{guess}' is in the word!")
        else:
            # Wrong guess
            self.attempts -= 1
            self.info_label.config(text=f"❌ '{guess}' is not in the word!")
        
        self.update_display()
        
        # Check win/loss conditions
        if "_" not in self.guessed_letters:
            self.handle_win()
        elif self.attempts <= 0:
            self.handle_loss()
    
    def use_hint(self):
        """Reveal a random hidden letter"""
        if self.hint_used:
            self.info_label.config(text="⚠️ You already used your hint!")
            return
        
        hidden_indices = [
            i for i, letter in enumerate(self.guessed_letters) if letter == "_"
        ]
        
        if not hidden_indices:
            return
        
        idx = random.choice(hidden_indices)
        revealed = self.current_word[idx]
        self.guessed_letters[idx] = revealed
        self.used_letters.add(revealed)
        self.hint_used = True
        
        self.info_label.config(text=f"💡 Hint used! Revealed letter: '{revealed}'")
        self.update_display()
        
        # Check if word is complete after hint
        if "_" not in self.guessed_letters:
            self.handle_win()
    
    def update_display(self):
        """Update all display variables"""
        self.word_var.set(" ".join(self.guessed_letters))
        self.attempts_var.set(f"❤️ {self.attempts}")
        
        used_text = ", ".join(sorted(self.used_letters)) if self.used_letters else "None"
        self.used_var.set(f"Used: {used_text}")
    
    def handle_win(self):
        """Handle winning the round"""
        points = Config.DIFFICULTY_LEVELS[self.difficulty]["points"]
        self.score += points
        self.user_data['total_wins'] += 1
        
        if self.score > self.user_data['high_score']:
            self.user_data['high_score'] = self.score
        
        self.end_round(won=True)
    
    def handle_loss(self):
        """Handle losing the round"""
        self.end_round(won=False)
    
    # ---------------- END ROUND ----------------
    def end_round(self, won: bool):
        """Display end round screen"""
        # Save game stats
        self.user_data['games_played'] += 1
        self.data_manager.save_user_data(self.username, self.user_data)
        
        # Disable input
        self.guess_entry.config(state="disabled")
        self.guess_btn.set_enabled(False)
        self.hint_btn.set_enabled(False)
        
        # Show result message
        if won:
            msg = f"🎉 Correct! The word was '{self.current_word}'"
            if self.score == self.user_data['high_score']:
                msg += "\n🏆 New High Score!"
        else:
            msg = f"💀 Game Over! The word was '{self.current_word}'"
        
        self.info_label.config(text=msg, fg=Config.ACCENT3 if won else Config.WARN)
        
        # Show action buttons
        btn_frame = tk.Frame(self.master, bg=Config.DARK_BG)
        btn_frame.pack(pady=20)
        
        RoundedButton(
            btn_frame, "Play Again", bg=Config.ACCENT3, fg=Config.DARK_BG,
            command=self.start_round, width=130
        ).pack(side="left", padx=10)
        
        RoundedButton(
            btn_frame, "Change Difficulty", bg=Config.ACCENT1, fg=Config.DARK_BG,
            command=self.setup_difficulty_screen, width=150
        ).pack(side="left", padx=10)
        
        RoundedButton(
            btn_frame, "Quit", bg=Config.ACCENT4, fg=Config.DARK_BG,
            command=self.master.destroy, width=130
        ).pack(side="left", padx=10)
    
    # ---------------- UTILITY ----------------
    def clear_screen(self):
        """Remove all widgets from screen"""
        for widget in self.master.winfo_children():
            widget.destroy()


# ---------------- MAIN ----------------
def main():
    """Application entry point"""
    try:
        root = tk.Tk()
        game = WordGuessGame(root)
        root.mainloop()
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {e}")
        raise


if __name__ == "__main__":
    main()
