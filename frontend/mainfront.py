import os
from tkinter import *
from tkinter import ttk
from frontend.frontroom_function import *

# assets/ is in the project root, next to the frontend and backend folders
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

window = Tk()
window.title("CAT's BudgetBuddy")

# App icon (Dock on a Mac, title bar / taskbar on Windows)
app_icon = PhotoImage(file=os.path.join(ASSETS, "budgetbuddy_icon.png"))
window.iconphoto(True, app_icon)
window.geometry("1240x900")
window.minsize(1060, 780)
window.config(bg=BG)
setup_styles()

window.columnconfigure(0, weight=1)
window.rowconfigure(4, weight=1)  # Expense Records grows a little when the window is resized
window.rowconfigure(5, weight=3)  # Expense Analysis gets most of the extra space

PAD_X = 22

# ======================================================================
# Header: paw + title + welcome line
# ======================================================================
header = Frame(window, bg=BG)
header.grid(row=0, column=0, pady=(10, 4))

logo_image = PhotoImage(file=os.path.join(ASSETS, "budgetbuddy_logo_small.png"))
logo = Label(header, image=logo_image, bg=BG)
logo.image = logo_image  # keep a reference so Tk doesn't throw the picture away
logo.grid(row=0, column=0, rowspan=2, padx=(0, 14))

Label(header, text="CAT's BudgetBuddy", font=(FONT, 34, "bold"), fg=DARK, bg=BG).grid(
    row=0, column=1, sticky="sw")
ui["subtitle"] = Label(header, text="", font=(FONT, 17), fg=DARK, bg=BG)
ui["subtitle"].grid(row=1, column=1, sticky="nw")

# ======================================================================
# Name + income
# ======================================================================
profile = make_panel(window)
profile.grid(row=1, column=0, sticky="ew", padx=PAD_X, pady=5)
profile.columnconfigure(4, weight=1)

make_label(profile, "Your Name:").grid(row=0, column=0, padx=(18, 10), pady=12)
ui["name_entry"] = make_entry(profile, 18)
ui["name_entry"].grid(row=0, column=1, ipady=5)

make_label(profile, "Monthly Income ($):").grid(row=0, column=2, padx=(30, 10))
ui["income_entry"] = make_entry(profile, 16)
ui["income_entry"].grid(row=0, column=3, ipady=5)
ui["income_entry"].bind("<Return>", lambda event: save_income())

ui["save_button"] = make_button(profile, "Save Income", GREEN_LIGHT, GREEN_LIGHT_HOVER, save_income, fg=DARK)
ui["save_button"].grid(row=0, column=4, sticky="ew", padx=(30, 18))

# ======================================================================
# Summary cards
# ======================================================================
cards = Frame(window, bg=BG)
cards.grid(row=2, column=0, sticky="ew", padx=PAD_X, pady=5)
for column in range(3):
    cards.columnconfigure(column, weight=1, uniform="card")

ui["income_card"] = make_card(cards, "Monthly Income", draw_money_bag, "#D6E8FA", "#9CC3EC")
ui["income_card"]["frame"].grid(row=0, column=0, sticky="nsew", padx=(0, 12))

ui["expense_card"] = make_card(cards, "Total Expenses", draw_receipt, "#FCDDE0", "#F1A9B0")
ui["expense_card"]["frame"].grid(row=0, column=1, sticky="nsew", padx=6)

ui["balance_card"] = make_card(cards, "Remaining Balance", draw_check, "#E3F7E6", "#A8DDB2")
ui["balance_card"]["frame"].grid(row=0, column=2, sticky="nsew", padx=(12, 0))

# ======================================================================
# Add an Expense
# ======================================================================
add_panel = make_panel(window, "Add an Expense")
add_panel.grid(row=3, column=0, sticky="ew", padx=PAD_X, pady=5)
add_panel.columnconfigure(1, weight=1)

make_label(add_panel, "Expense Name:").grid(row=1, column=0, padx=(18, 10), pady=(4, 12))
ui["expense_name_entry"] = make_entry(add_panel, 16)
ui["expense_name_entry"].grid(row=1, column=1, sticky="ew", ipady=5, pady=(4, 12))

make_label(add_panel, "Category:").grid(row=1, column=2, padx=(22, 10), pady=(4, 12))
ui["category_box"] = ttk.Combobox(add_panel, font=(FONT, 15), width=13)  # type a new name to make a new category
ui["category_box"].grid(row=1, column=3, pady=(4, 12))

make_label(add_panel, "Amount ($):").grid(row=1, column=4, padx=(22, 10), pady=(4, 12))
ui["amount_entry"] = make_entry(add_panel, 9)
ui["amount_entry"].grid(row=1, column=5, ipady=5, pady=(4, 12))
ui["amount_entry"].bind("<Return>", lambda event: add_expense())

make_button(add_panel, "Add Expense", GREEN, GREEN_HOVER, add_expense).grid(
    row=1, column=6, padx=(18, 8), pady=(4, 12))
make_button(add_panel, "Delete Selected", RED, RED_HOVER, delete_selected).grid(
    row=1, column=7, padx=(0, 18), pady=(4, 12))

# ======================================================================
# Expense Records table
# ======================================================================
records = make_panel(window, "Expense Records")
records.grid(row=4, column=0, sticky="nsew", padx=PAD_X, pady=5)
records.columnconfigure(0, weight=1)
records.rowconfigure(1, weight=1)

ui["tree"] = ttk.Treeview(records, columns=("name", "category", "amount"), show="headings", height=5)
ui["tree"].heading("name", text="Expense Name", anchor="w")
ui["tree"].heading("category", text="Category", anchor="w")
ui["tree"].heading("amount", text="Amount ($)", anchor="w")
ui["tree"].column("name", width=420, anchor="w")
ui["tree"].column("category", width=420, anchor="w")
ui["tree"].column("amount", width=220, anchor="w")
ui["tree"].tag_configure("odd", background="#F6F9FC")
ui["tree"].grid(row=1, column=0, sticky="nsew", padx=(14, 0), pady=(2, 14))
ui["tree"].bind("<Delete>", lambda event: delete_selected())
ui["tree"].bind("<BackSpace>", lambda event: delete_selected())

scrollbar = ttk.Scrollbar(records, orient="vertical", command=ui["tree"].yview)
scrollbar.grid(row=1, column=1, sticky="ns", padx=(0, 14), pady=(2, 14))
ui["tree"].config(yscrollcommand=scrollbar.set)

# ======================================================================
# Expense Analysis: pie chart + bar chart
# ======================================================================
analysis = make_panel(window, "Expense Analysis")
analysis.grid(row=5, column=0, sticky="nsew", padx=PAD_X, pady=(5, 16))
analysis.columnconfigure(0, weight=1, uniform="chart")
analysis.columnconfigure(1, weight=1, uniform="chart")
analysis.rowconfigure(1, weight=1)

for column, key, draw in ((0, "pie_canvas", draw_pie_chart), (1, "bar_canvas", draw_bar_chart)):
    box = Frame(analysis, bg="white", highlightthickness=1, highlightbackground=BORDER)
    box.grid(row=1, column=column, sticky="nsew", padx=(14, 7) if column == 0 else (7, 14), pady=(2, 14))
    ui[key] = Canvas(box, bg="white", highlightthickness=0, height=240)
    ui[key].pack(fill=BOTH, expand=True, padx=4, pady=4)
    ui[key].bind("<Configure>", draw)  # redraw whenever the chart changes size

# ======================================================================
# Load saved data from the backend and start
# ======================================================================
load_saved_profile()
refresh_all()
ui["expense_name_entry"].focus_set()

window.mainloop()
