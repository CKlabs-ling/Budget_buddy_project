from tkinter import *
from tkinter import messagebox
from backend.libary.backroom_functions import calc_balance, financial_status
from backend.libary.classes import Budget

def submit(user_entry, window):
    entername = user_entry.get()

    messagebox.showinfo(
        "Welcome to BudgetBuddy",
        f"Hey {entername}, this is BudgetBuddy! Your Personal Budgeting Assistant."
    )

    # Remove the old screen
    for widget in window.winfo_children():
        widget.destroy()


def delete(user_entry):
    user_entry.delete(0,END)

def backspace(user_entry):
    user_entry.delete(len(user_entry.get())-1 ,END)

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
