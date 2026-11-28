from tkinter import *
from frontend.frontroom_function import *
from backend.libary.backroom_functions import calc_balance, financial_status
from backend.libary.classes import Budget

window = Tk() #make the window
window.geometry("1280x720")
window.title("CAT's BudgetBuddy")



user_entry = Entry(window,
                   font = ("Arial", 30),
                   width = 25,
                   bg="GRAY",
                   fg= "BLACK",
                   bd=3,
                   relief="solid",
                   highlightthickness=1,
                   highlightbackground="#2E86C1")
user_entry.pack(side = LEFT)

Enter_bt = Button(window,
                  text = "submit",
                  command = lambda: submit(user_entry))
Enter_bt.pack(side = RIGHT)

delete_bt = Button(window,
                  text = "Delete",
                  command = lambda : delete(user_entry))
delete_bt.pack(side = RIGHT)

backspace_bt = Button(window,
                  text = "Backspace",
                  command = lambda : backspace(user_entry))
backspace_bt.pack(side = RIGHT)

window.mainloop()#place window on screen