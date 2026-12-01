from tkinter import *
from frontend.frontroom_function import *
from backend.libary.backroom_functions import calc_balance, financial_status
from backend.libary.classes import Budget

window = Tk() #make the window1
window.geometry("820x380")
window.title("CAT's BudgetBuddy")
window.config(bg="#EAF4FF")

# Window1 heading
title = Label(
    window,
    text="Welcome to BudgetBuddy!",
    font=("Arial", 35, "bold"),
    fg="#1F3A5F",
    bg="#EAF4FF"
)
title.pack(pady=30)

user_entry = Entry(window,
                   font = ("Arial", 30),
                   width = 25,
                   bg="GRAY",
                   fg= "BLACK",
                   bd=3,
                   relief="solid",
                   highlightthickness=1,
                   highlightbackground="#2E86C1")
user_entry.insert(0, "Enter name...")
user_entry.pack(pady=20)

user_entry.bind("<FocusIn>", on_click)
user_entry.bind("<FocusOut>", on_leave)

# Submit button
Enter_bt = Button(
    window,
    text="Submit",
    font=("Arial", 16),
    fg="black",
    bg="green",
    command=lambda: submit(user_entry,window)
)
Enter_bt.pack(pady=10)

# Delete button
delete_bt = Button(
    window,
    text="Delete",
    font=("Arial", 16),
    command=lambda: delete(user_entry)
)
delete_bt.pack(pady=10)

# Backspace button
backspace_bt = Button(
    window,
    text="Backspace",
    font=("Arial", 16),
    command=lambda: backspace(user_entry)
)
backspace_bt.pack(pady=10)

window.mainloop()#place window on screen

# Only open window 2 if a name was actually submitted
if user_data["name"] != "":

    income_window = Tk()   # fine now, because window1 is fully destroyed
    income_window.geometry("820x380")
    income_window.title("CAT's BudgetBuddy - Income")
    income_window.config(bg="#EAF4FF")

#welcome header
    welcome = Label(
        income_window,
        text=f"Welcome, {user_data['name']}!",
        font=("Arial", 35, "bold"),
        fg="#1F3A5F",
        bg="#EAF4FF"
    )
    welcome.pack(pady=30)

#asking income
    income_label = Label(
        income_window,
        text="Enter your monthly income:",
        font=("Arial", 20),
        bg="#EAF4FF"
    )
    income_label.pack(pady=20)

#asking input
    income_entry = Entry(
        income_window,
        font=("Arial", 25),
        width=20,
        bd=3,
        relief="solid"
    )
    income_entry.pack(pady=20)

    income_button = Button(
        income_window,
        text="Show Pie Chart",
        font=("Arial", 16),
        fg="black",
        bg="#58D68D",
        command=lambda: submit_income(income_entry, income_window)
    )
    income_button.pack(pady=10)

    income_window.mainloop()