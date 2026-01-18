import tkinter as tk
from tkinter import messagebox
import ctypes
import os

# --- НАЛАШТУВАННЯ ІНТЕГРАЦІЇ З C++ ---
current_dir = os.path.dirname(os.path.abspath(__file__))
dll_path = os.path.join(current_dir, "connect4_lib.dll")

try:
    lib = ctypes.CDLL(dll_path)
except OSError:
    print(f"ПОМИЛКА: Файл {dll_path} не знайдено!")
    print("Спочатку скомпілюйте C++ файл командою: cl /LD connect4_lib.cpp")
    exit()

# Налаштування типів даних
lib.create_game.restype = ctypes.c_void_p
lib.make_move.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
lib.make_move.restype = ctypes.c_int
lib.check_winner.argtypes = [ctypes.c_void_p]
lib.check_winner.restype = ctypes.c_int
lib.get_ai_move.argtypes = [ctypes.c_void_p, ctypes.c_int]
lib.get_ai_move.restype = ctypes.c_int
lib.reset_game.argtypes = [ctypes.c_void_p]

# --- КЛАС ГРАФІЧНОГО ІНТЕРФЕЙСУ ---
class Connect4App:
    def __init__(self, root):
        self.root = root
        self.root.title("Могутня Четвірка (C++ AI)")
        self.root.resizable(False, False)

        # Створення гри
        self.game_ptr = lib.create_game()
        
        self.turn = 1      # 1 = Людина, 2 = Комп'ютер
        self.game_over = False
        self.ai_depth = 4  # Складність за замовчуванням (Середня)

        # Розміри поля
        self.cell_size = 80
        self.rows = 6
        self.cols = 7
        self.width = self.cols * self.cell_size
        self.height = (self.rows + 1) * self.cell_size
        
        # Створення меню
        self.create_menu()

        # Полотно
        self.canvas = tk.Canvas(root, width=self.width, height=self.height, bg='#2c3e50')
        self.canvas.pack()

        # Події
        self.canvas.bind("<Button-1>", self.handle_click)
        self.canvas.bind("<Motion>", self.handle_motion)

        self.draw_board()
        self.show_message("Твій хід! (Червоні)")

    def create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # Меню "Гра"
        game_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Гра", menu=game_menu)
        game_menu.add_command(label="Нова гра", command=self.reset_game)
        game_menu.add_separator()
        game_menu.add_command(label="Вихід", command=self.root.quit)

        # Меню "Складність"
        difficulty_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Складність", menu=difficulty_menu)
        
        self.diff_var = tk.IntVar(value=4)
        difficulty_menu.add_radiobutton(label="Легкий (Глибина 2)", variable=self.diff_var, value=2, command=self.set_difficulty)
        difficulty_menu.add_radiobutton(label="Середній (Глибина 4)", variable=self.diff_var, value=4, command=self.set_difficulty)
        difficulty_menu.add_radiobutton(label="Складний (Глибина 6)", variable=self.diff_var, value=6, command=self.set_difficulty)
        difficulty_menu.add_radiobutton(label="Експерт (Глибина 8)", variable=self.diff_var, value=8, command=self.set_difficulty)

    def set_difficulty(self):
        self.ai_depth = self.diff_var.get()
        print(f"Складність змінено. Глибина пошуку: {self.ai_depth}")

    def reset_game(self):
        lib.reset_game(self.game_ptr)
        self.turn = 1
        self.game_over = False
        self.draw_board()
        self.show_message("Нова гра! Твій хід")

    def draw_board(self):
        self.canvas.delete("all")
        for r in range(self.rows):
            for c in range(self.cols):
                x0 = c * self.cell_size
                y0 = (r + 1) * self.cell_size
                x1 = x0 + self.cell_size
                y1 = y0 + self.cell_size
                
                self.canvas.create_rectangle(x0, y0, x1, y1, fill='#3498db', outline='#2980b9')
                self.canvas.create_oval(x0 + 5, y0 + 5, x1 - 5, y1 - 5, fill='#ecf0f1', tags=f"cell_{r}_{c}")

        self.indicator = self.canvas.create_oval(0, 0, 0, 0, fill='#e74c3c', state='hidden')

    def update_board_visual(self, row, col, player):
        color = '#e74c3c' if player == 1 else '#f1c40f'
        tag = f"cell_{row}_{col}"
        self.canvas.itemconfig(tag, fill=color)

    def handle_motion(self, event):
        if self.game_over or self.turn != 1: return
        col = event.x // self.cell_size
        if 0 <= col < self.cols:
            x = col * self.cell_size + 5
            self.canvas.coords(self.indicator, x, 5, x + self.cell_size - 5, self.cell_size - 5)
            self.canvas.itemconfig(self.indicator, state='normal', fill='#e74c3c')

    def handle_click(self, event):
        if self.game_over or self.turn != 1: return

        col = event.x // self.cell_size
        if 0 <= col < self.cols:
            row = lib.make_move(self.game_ptr, col, 1)
            
            if row != -1:
                self.update_board_visual(row, col, 1)
                if self.check_status(1): return
                
                self.turn = 2
                self.canvas.itemconfig(self.indicator, state='hidden')
                self.show_message("Думає комп'ютер...")
                self.root.after(500, self.ai_move)

    def ai_move(self):
        # ТУТ ВИКОРИСТОВУЄТЬСЯ ВИБРАНА СКЛАДНІСТЬ
        col = lib.get_ai_move(self.game_ptr, self.ai_depth)
        
        row = lib.make_move(self.game_ptr, col, 2)
        if row != -1:
            self.update_board_visual(row, col, 2)
            if self.check_status(2): return
            
            self.turn = 1
            self.show_message("Твій хід!")

    def check_status(self, player):
        winner = lib.check_winner(self.game_ptr)
        if winner != 0:
            text = "ТИ ВИГРАВ! 🎉" if winner == 1 else "КОМП'ЮТЕР ВИГРАВ! 🤖"
            color = "green" if winner == 1 else "red"
            self.show_message(text, color)
            messagebox.showinfo("Кінець гри", text)
            self.game_over = True
            return True
        return False

    def show_message(self, text, color="black"):
        self.canvas.delete("status_text")
        self.canvas.create_text(self.width/2, self.cell_size/2, text=text, fill=color, font=("Arial", 16, "bold"), tag="status_text")

if __name__ == "__main__":
    root = tk.Tk()
    app = Connect4App(root)
    root.mainloop()