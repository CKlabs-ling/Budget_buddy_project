import math
from tkinter import *
from tkinter import ttk, messagebox
from backend.libary.backroom_functions import calc_balance, get_status_message, save_profile, load_profile
from backend.libary.classes import Budget

# ======================================================================
# Look and feel
# ======================================================================
FONT = "Helvetica"
BG = "#EAF4FF"          # window background
PANEL = "#F3F8FE"       # section background
BORDER = "#C6DAF0"      # section border
DARK = "#13294B"        # headings
TEXT = "#1F2D3D"        # normal text

GREEN = "#2EAE4F"
GREEN_HOVER = "#259443"
GREEN_LIGHT = "#6FD68C"
GREEN_LIGHT_HOVER = "#5BC779"
RED = "#E5484D"
RED_HOVER = "#C93A3F"

# one color per category (same color in the pie chart and the bar chart)
PALETTE = ["#3B8FDB", "#F39A2B", "#9B59B6", "#5CB85C", "#E74C3C", "#1ABC9C", "#F1C40F", "#E67E22"]
REMAINING_COLOR = "#AED6F1"

DEFAULT_CATEGORIES = ["Food", "Car", "Entertainment", "Housing", "Utilities", "Shopping", "Health", "Other"]

user_data = {"name": "", "income": 0.0}

# Widgets the functions below need to update. mainfront.py fills this in.
ui = {}


# ======================================================================
# Small helpers
# ======================================================================
def money(amount):
    sign = "-" if amount < 0 else ""
    return f"{sign}${abs(amount):,.2f}"


def short_number(amount):
    """120 -> '120', 12.5 -> '12.50' (used for chart labels)."""
    return f"{amount:,.0f}" if amount == int(amount) else f"{amount:,.2f}"


def setup_styles():
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Treeview", font=(FONT, 13), rowheight=28, background="white",
                    fieldbackground="white", foreground=TEXT, bordercolor=BORDER)
    style.configure("Treeview.Heading", font=(FONT, 13, "bold"), background="#E2E9F2",
                    foreground=TEXT, relief="flat", padding=5)
    style.map("Treeview", background=[("selected", "#3B8FDB")], foreground=[("selected", "white")])
    style.configure("TCombobox", padding=5, fieldbackground="white", background="white")


def make_button(parent, text, color, hover_color, command, fg="white", size=14):
    """A colored button. (Normal Tk buttons ignore bg colors on a Mac, so this uses a Label.)"""
    button = Label(parent, text=text, bg=color, fg=fg, font=(FONT, size, "bold"),
                   padx=16, pady=7, cursor="hand2",
                   highlightthickness=1, highlightbackground=hover_color)
    button.bind("<Button-1>", lambda event: command())
    button.bind("<Enter>", lambda event: button.config(bg=hover_color))
    button.bind("<Leave>", lambda event: button.config(bg=color))
    return button


def make_entry(parent, width):
    return Entry(parent, font=(FONT, 15), width=width, bg="white", fg=TEXT,
                 relief="solid", bd=1, highlightthickness=0, insertbackground=TEXT)


def make_panel(parent, title=None):
    """A light section with a thin border and an optional heading in row 0."""
    panel = Frame(parent, bg=PANEL, highlightthickness=1, highlightbackground=BORDER)
    if title:
        Label(panel, text=title, font=(FONT, 19, "bold"), fg=DARK, bg=PANEL).grid(
            row=0, column=0, columnspan=20, sticky="w", padx=14, pady=(8, 2))
    return panel


def make_label(parent, text, bg=PANEL):
    return Label(parent, text=text, font=(FONT, 15), fg=TEXT, bg=bg)


# ======================================================================
# Icons (drawn with shapes, so no image files are needed)
# ======================================================================
def draw_paw(canvas):
    color = DARK
    canvas.create_oval(26, 40, 70, 78, fill=color, outline="")   # main pad
    canvas.create_oval(4, 28, 22, 50, fill=color, outline="")    # toes
    canvas.create_oval(22, 6, 42, 32, fill=color, outline="")
    canvas.create_oval(52, 6, 72, 32, fill=color, outline="")
    canvas.create_oval(72, 28, 90, 50, fill=color, outline="")


def draw_money_bag(canvas):
    canvas.delete("all")
    bag = "#2E5C8A"
    canvas.create_polygon(26, 22, 44, 22, 50, 8, 41, 13, 35, 6, 29, 13, 20, 8, fill=bag, outline="")
    canvas.create_oval(10, 22, 60, 68, fill=bag, outline="")
    canvas.create_rectangle(24, 20, 46, 25, fill="#1B3A5C", outline="")
    canvas.create_oval(21, 32, 49, 60, fill="#F5C542", outline="#C9962B", width=2)
    canvas.create_text(35, 46, text="$", font=(FONT, 16, "bold"), fill=bag)


def draw_receipt(canvas):
    canvas.delete("all")
    points = [16, 6, 54, 6, 54, 60]
    x = 54
    up = True
    while x > 16:  # zig-zag bottom edge
        x -= 4.75
        points += [x, 64 if up else 60]
        up = not up
    points += [16, 6]
    canvas.create_polygon(points, fill="#C2413B", outline="")
    for y in (18, 28, 38):
        canvas.create_line(24, y, 46, y, fill="white", width=3)
    canvas.create_line(24, 48, 38, 48, fill="white", width=3)
    canvas.create_oval(42, 45, 47, 50, fill="white", outline="")


def draw_check(canvas):
    canvas.delete("all")
    canvas.create_oval(6, 6, 64, 64, fill="#1E8E4E", outline="")
    canvas.create_line(21, 36, 31, 46, 50, 24, fill="white", width=7,
                       capstyle="round", joinstyle="round")


def draw_warning(canvas):
    canvas.delete("all")
    canvas.create_oval(6, 6, 64, 64, fill="#C0392B", outline="")
    canvas.create_text(35, 34, text="!", font=(FONT, 34, "bold"), fill="white")


def make_card(parent, title, draw_icon, bg, border):
    """One of the three summary cards (icon on the left, title and big number on the right)."""
    card = {}
    card["frame"] = Frame(parent, bg=bg, highlightthickness=1, highlightbackground=border)
    card["icon"] = Canvas(card["frame"], width=70, height=70, bg=bg, highlightthickness=0)
    card["icon"].grid(row=0, column=0, rowspan=3, padx=(22, 14), pady=12)
    card["title"] = Label(card["frame"], text=title, font=(FONT, 17), fg=DARK, bg=bg)
    card["title"].grid(row=0, column=1, sticky="sw", pady=(12, 0))
    card["value"] = Label(card["frame"], text="$0.00", font=(FONT, 28, "bold"), fg="#111111", bg=bg)
    card["value"].grid(row=1, column=1, sticky="w")
    card["note"] = Label(card["frame"], text="", font=(FONT, 11), fg=TEXT, bg=bg)
    card["note"].grid(row=2, column=1, sticky="nw", pady=(0, 10))
    card["frame"].columnconfigure(1, weight=1)
    draw_icon(card["icon"])
    return card


def recolor_card(card, bg, border):
    for name in ("frame", "icon", "title", "value", "note"):
        card[name].config(bg=bg)
    card["frame"].config(highlightbackground=border)


# ======================================================================
# Reading data from the backend
# ======================================================================
def get_category_totals():
    """{category: total} for every category that has spending, in saved order."""
    totals = {}
    for category, expenses in Budget.read_all_data().items():
        total = sum(expenses.values())
        if total > 0:
            totals[category] = total
    return totals


def get_category_colors():
    """Give every saved category its own color, based on its position in the saved file,
    so a category keeps the same color even when other categories have no spending."""
    names = Budget.read_all_data().keys()
    return {name: PALETTE[index % len(PALETTE)] for index, name in enumerate(names)}


# ======================================================================
# Button actions
# ======================================================================
def load_saved_profile():
    name, income = load_profile()
    user_data["name"] = name
    user_data["income"] = income

    ui["name_entry"].delete(0, END)
    ui["name_entry"].insert(0, name)
    ui["income_entry"].delete(0, END)
    if income:
        ui["income_entry"].insert(0, f"{income:.2f}")
    update_subtitle()


def update_subtitle():
    if user_data["name"]:
        ui["subtitle"].config(text=f"Welcome, {user_data['name']}! Manage your monthly budget.")
    else:
        ui["subtitle"].config(text="Welcome! Enter your name and income to get started.")


def save_income():
    name = ui["name_entry"].get().strip()
    if name == "":
        messagebox.showwarning("BudgetBuddy", "Please enter your name.")
        return

    try:
        income = float(ui["income_entry"].get().strip().replace("$", "").replace(",", ""))
        if income < 0:
            raise ValueError
    except ValueError:
        messagebox.showwarning("BudgetBuddy", "Please enter a valid monthly income, e.g. 3000.")
        return

    user_data["name"] = name
    user_data["income"] = income
    save_profile(name, income)

    ui["income_entry"].delete(0, END)
    ui["income_entry"].insert(0, f"{income:.2f}")
    update_subtitle()
    refresh_all()

    # quick "Saved" feedback on the button instead of a popup
    ui["save_button"].config(text="Saved ✓")
    ui["save_button"].after(1500, lambda: ui["save_button"].config(text="Save Income"))


def add_expense():
    name = ui["expense_name_entry"].get()
    category_name = ui["category_box"].get().strip()
    amount = ui["amount_entry"].get()

    try:
        category_name = Budget.clean_name(category_name, "Category")

        # typing a category that doesn't exist yet creates it
        if category_name not in Budget.read_all_data():
            Budget(category_name).create()

        Budget(category_name).add_expense_item(name, amount)
    except ValueError as error:
        messagebox.showwarning("BudgetBuddy", str(error))
        return

    ui["expense_name_entry"].delete(0, END)
    ui["amount_entry"].delete(0, END)
    ui["expense_name_entry"].focus_set()
    refresh_all(select=(category_name, name.strip()))


def delete_selected():
    selected_rows = ui["tree"].selection()
    if not selected_rows:
        messagebox.showwarning("BudgetBuddy", "Click an expense in Expense Records first.")
        return

    if len(selected_rows) == 1:
        category_name, expense_name = ui["row_map"][selected_rows[0]]
        question = f"Delete '{expense_name}' from {category_name}?"
    else:
        question = f"Delete these {len(selected_rows)} expenses?"

    if not messagebox.askyesno("Delete expense", question):
        return

    for row in selected_rows:
        category_name, expense_name = ui["row_map"][row]
        Budget(category_name).remove_expense_item(expense_name)

    refresh_all()


# ======================================================================
# Refreshing the screen
# ======================================================================
def refresh_all(select=None):
    """Reload everything from the backend and redraw the whole dashboard."""
    all_data = Budget.read_all_data()
    refresh_table(all_data, select)
    refresh_category_box(all_data)
    refresh_cards(all_data)
    draw_pie_chart()
    draw_bar_chart()


def refresh_table(all_data, select=None):
    tree = ui["tree"]
    tree.delete(*tree.get_children())
    ui["row_map"] = {}

    row_number = 0
    for category_name, expenses in all_data.items():
        for expense_name, cost in expenses.items():
            stripe = "even" if row_number % 2 == 0 else "odd"
            row = tree.insert("", END, values=(expense_name, category_name, f"{cost:,.2f}"), tags=(stripe,))
            ui["row_map"][row] = (category_name, expense_name)
            if select == (category_name, expense_name):
                tree.selection_set(row)
                tree.see(row)
            row_number += 1


def refresh_category_box(all_data):
    saved = list(all_data.keys())
    extra = [name for name in DEFAULT_CATEGORIES if name not in saved]
    ui["category_box"].config(values=saved + extra)
    if ui["category_box"].get() == "":
        ui["category_box"].set((saved + extra)[0])


def refresh_cards(all_data):
    income = user_data["income"]
    total_expenses = sum(sum(expenses.values()) for expenses in all_data.values())
    expense_count = sum(len(expenses) for expenses in all_data.values())
    balance = calc_balance(income, total_expenses)

    ui["income_card"]["value"].config(text=money(income))
    ui["income_card"]["note"].config(text="" if income else "Not set yet - enter it above")

    ui["expense_card"]["value"].config(text=money(total_expenses))
    ui["expense_card"]["note"].config(
        text=f"{expense_count} expense{'s' if expense_count != 1 else ''} "
             f"in {len(all_data)} categor{'ies' if len(all_data) != 1 else 'y'}"
    )

    balance_card = ui["balance_card"]
    balance_card["value"].config(text=money(balance))
    balance_card["note"].config(text=get_status_message(balance))
    if balance < 0:
        recolor_card(balance_card, "#FCDDE0", "#F1A9B0")
        draw_warning(balance_card["icon"])
    else:
        recolor_card(balance_card, "#E3F7E6", "#A8DDB2")
        draw_check(balance_card["icon"])


def draw_pie_chart(event=None):
    canvas = ui["pie_canvas"]
    canvas.delete("all")
    width, height = canvas.winfo_width(), canvas.winfo_height()
    if width < 100 or height < 100:
        return  # not on screen yet

    canvas.create_text(width / 2, 18, text="Income and Expense Breakdown",
                       font=(FONT, 15, "bold"), fill=TEXT)

    income = user_data["income"]
    totals = get_category_totals()
    colors = get_category_colors()
    total_expenses = sum(totals.values())
    remaining = max(income - total_expenses, 0.0)
    chart_total = max(income, total_expenses)

    radius = max(min(width * 0.27, (height - 50) / 2), 20)
    center_x = 20 + radius + width * 0.05
    center_y = 36 + (height - 36) / 2

    if chart_total <= 0:
        canvas.create_oval(center_x - radius, center_y - radius, center_x + radius, center_y + radius,
                           fill="#E1E6EC", outline="")
        canvas.create_text(center_x + radius + 30, center_y, anchor="w", width=width - center_x - radius - 40,
                           text="Add your income and some expenses to see the breakdown.",
                           font=(FONT, 13), fill=TEXT)
        return

    slices = [(name, amount, colors[name]) for name, amount in totals.items()]
    if remaining > 0:
        slices.append(("Remaining", remaining, REMAINING_COLOR))

    box = (center_x - radius, center_y - radius, center_x + radius, center_y + radius)
    start = 90  # 12 o'clock, going clockwise
    for name, amount, color in slices:
        extent = -amount / chart_total * 360
        if abs(extent) >= 359.99:
            canvas.create_oval(*box, fill=color, outline="white", width=2)
        else:
            canvas.create_arc(*box, start=start, extent=extent, fill=color, outline="white", width=2)

        percent = amount / chart_total * 100
        if percent >= 8:  # only label slices big enough to fit text
            middle = math.radians(start + extent / 2)
            label_x = center_x + radius * 0.62 * math.cos(middle)
            label_y = center_y - radius * 0.62 * math.sin(middle)
            canvas.create_text(label_x, label_y, text=f"{percent:.1f}%", font=(FONT, 12, "bold"),
                               fill=DARK if color == REMAINING_COLOR else "white")
        start += extent

    # legend
    legend_x = center_x + radius + 40
    step = min(30, (height - 60) / max(len(slices) + 1, 1))
    legend_y = center_y - step * (len(slices) - 1) / 2
    for name, amount, color in slices:
        canvas.create_rectangle(legend_x, legend_y - 8, legend_x + 16, legend_y + 8, fill=color, outline="")
        canvas.create_text(legend_x + 26, legend_y, text=name, anchor="w", font=(FONT, 13), fill=TEXT)
        legend_y += step

    if total_expenses > income:
        canvas.create_text(legend_x, legend_y + 4, anchor="w", font=(FONT, 12, "bold"), fill="#C0392B",
                           text=f"Over budget by {money(total_expenses - income)}")


def nice_ceiling(value):
    """Round up to a tidy axis maximum: 950 -> 1000, 130 -> 150, 42 -> 50."""
    if value <= 0:
        return 1
    power = 10 ** math.floor(math.log10(value))
    for multiple in (1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10):
        if multiple * power >= value:
            return multiple * power
    return 10 * power


def draw_bar_chart(event=None):
    canvas = ui["bar_canvas"]
    canvas.delete("all")
    width, height = canvas.winfo_width(), canvas.winfo_height()
    if width < 100 or height < 100:
        return

    canvas.create_text(width / 2, 18, text="Expenses by Category", font=(FONT, 15, "bold"), fill=TEXT)

    totals = get_category_totals()
    colors = get_category_colors()
    if not totals:
        canvas.create_text(width / 2, height / 2, text="No expenses yet.", font=(FONT, 13), fill=TEXT)
        return

    left, right, top, bottom = 80, width - 20, 48, height - 56
    axis_max = nice_ceiling(max(totals.values()) * 1.05)  # a little headroom for the value labels

    # horizontal grid lines and y-axis numbers
    for i in range(6):
        value = axis_max * i / 5
        y = bottom - (bottom - top) * i / 5
        canvas.create_line(left, y, right, y, fill="#E6EBF1")
        canvas.create_line(left - 5, y, left, y, fill=TEXT)
        canvas.create_text(left - 9, y, text=short_number(value), anchor="e", font=(FONT, 12), fill=TEXT)

    canvas.create_text(20, (top + bottom) / 2, text="Amount ($)", angle=90, font=(FONT, 12), fill=TEXT)

    slot = (right - left) / len(totals)
    bar_width = min(slot * 0.75, 120)
    for index, (name, amount) in enumerate(totals.items()):
        slot_left = left + index * slot
        if index > 0:
            canvas.create_line(slot_left, top, slot_left, bottom, fill="#F0F3F7")

        x0 = slot_left + (slot - bar_width) / 2
        y0 = bottom - (bottom - top) * amount / axis_max
        canvas.create_rectangle(x0, y0, x0 + bar_width, bottom, fill=colors[name], outline="")
        canvas.create_text(x0 + bar_width / 2, y0 - 10, text=short_number(amount),
                           font=(FONT, 12, "bold"), fill=TEXT)

        label = name if len(name) <= 14 else name[:13] + "…"
        canvas.create_text(slot_left + slot / 2, bottom + 15, text=label, font=(FONT, 12), fill=TEXT)

    # axes
    canvas.create_line(left, top, left, bottom, fill=TEXT)
    canvas.create_line(left, bottom, right, bottom, fill=TEXT)
    canvas.create_text((left + right) / 2, bottom + 38, text="Categories", font=(FONT, 12), fill=TEXT)
