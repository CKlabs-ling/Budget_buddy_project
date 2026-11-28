from tkinter import *
from tkinter import messagebox
from backend.libary.backroom_functions import calc_balance, financial_status
from backend.libary.classes import Budget

def submit(user_entry):
    entername = user_entry.get()
    messagebox.showinfo(
        "Welcome to BudgetBuddy",
        f"Hey {entername}, this is BudgetBuddy! Your Personal Budgeting Assistant."
    )
    user_entry.config(state = DISABLED)

def delete(user_entry):
    user_entry.delete(0,END)

def backspace(user_entry):
    user_entry.delete(len(user_entry.get())-1 ,END)
