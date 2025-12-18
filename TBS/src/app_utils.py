# app_utils.py
import tkinter as tk
from auth import AuthSystem


def show_login_again():

    root = tk.Tk()
    root.title("CallACab – Login")


    def handle_success(user_info):

        root.user_info = user_info
        root.destroy()

    auth = AuthSystem(handle_success)
    auth.show_login()
    root.mainloop()


    return getattr(root, "user_info", None)
