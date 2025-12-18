#main.py
import tkinter as tk
from auth import AuthSystem
from dashboard import Dashboard


class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("CallACab")
        self.root.geometry("900x650")
        self.show_login()

    def clear_root(self):
        for w in self.root.winfo_children():
            w.destroy()

    def show_login(self):
        self.clear_root()
        self.auth = AuthSystem(self.on_login_success)
        self.auth.show_login_on_existing_root(self.root)

    def on_login_success(self, user_info: dict):
        self.clear_root()
        Dashboard(self.root, user_info, on_logout=self.show_login)

    def run(self):
        self.root.mainloop()




if __name__ == "__main__":
    App().run()

