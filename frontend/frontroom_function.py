from tkinter import *
from tkinter import messagebox
from backend.libary.backroom_functions import calc_balance, financial_status
from backend.libary.classes import Budget

user_data = {"name": ""}

def submit(user_entry, window):
    entername = user_entry.get().strip()

    # reject empty or placeholder input
    if entername == "" or entername == "Enter name...":
        messagebox.showwarning("BudgetBuddy", "Please enter your name.")
        return

    user_data["name"] = entername  # save BEFORE destroying anything

    messagebox.showinfo(
        "Welcome to BudgetBuddy",
        f"Hey {entername}, this is BudgetBuddy! Your Personal Budgeting Assistant."
    )

    window.destroy()


def delete(user_entry):
    user_entry.delete(0,END)

def backspace(user_entry):
    text = user_entry.get()
    if text:
        user_entry.delete(len(text) - 1, END)

def on_click(event):
    entry = event.widget
    if entry.get() == "Enter name...":
        entry.delete(0, END)
        entry.config(fg ="black")

def on_leave(event):
    entry = event.widget
    if entry.get() == "":
        entry.insert(0, "Enter name...")
        entry.config(fg ="gray")

def Pi_chart():
    pass

def expense_list():
    pass