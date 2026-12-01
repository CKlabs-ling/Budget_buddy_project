from tkinter import *
from tkinter import messagebox
import os
from backend.libary.backroom_functions import calc_balance, financial_status
from backend.libary.classes import Budget

<<<<<<< HEAD
user_data = {"name": "", "monthly income" : ""}
chart_data = []
expense_list = {}
=======
user_data = {"name": "", "income": 0.0}
>>>>>>> 2714b2ac931a04178d3a9947bfc18f08a1cf27d6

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

def income_enter(income_entry):
    income = float(income_entry.get())

    if income == "":
        messagebox.showerror("Error", "Please enter your income!")
    else:
        try:
            income = float(income)
            messagebox.showinfo(
                "Income Submitted",
                f"Your monthly income is ${income:.2f}"
            )
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid number!")

    user_data["monthly income"] = income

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

<<<<<<< HEAD
def Pie_chart():
    pass
=======


def submit_income(income_entry, window):
    try:
        income = float(income_entry.get().strip())
        if income < 0:
            raise ValueError
    except ValueError:
        messagebox.showwarning("BudgetBuddy", "Please enter a valid monthly income.")
        return

    user_data["income"] = income
    Pi_chart(income)


def load_expense_category_totals():
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    expense_file = os.path.join(project_root, "expense_data.txt")
    category_totals = {}
    current_category = None

    try:
        with open(expense_file, "r") as data:
            for raw_line in data:
                line = raw_line.strip()

                if not line:
                    current_category = None
                elif ": $" not in line:
                    current_category = line
                    category_totals.setdefault(current_category, 0.0)
                elif current_category is not None:
                    _, cost_text = line.split(": $", 1)
                    category_totals[current_category] += float(cost_text)
    except (FileNotFoundError, ValueError):
        return {}

    return {name: total for name, total in category_totals.items() if total > 0}


def Pi_chart(income):
    chart_window = Toplevel()
    chart_window.title("CAT's BudgetBuddy - Expense Pie Chart")
    chart_window.geometry("820x520")
    chart_window.config(bg="#EAF4FF")

    Label(
        chart_window,
        text="Income and Expenses",
        font=("Arial", 24, "bold"),
        fg="#1F3A5F",
        bg="#EAF4FF"
    ).pack(pady=10)

    canvas = Canvas(chart_window, width=430, height=430, bg="#EAF4FF", highlightthickness=0)
    canvas.pack(side=LEFT, padx=20)

    legend_frame = Frame(chart_window, bg="#EAF4FF")
    legend_frame.pack(side=LEFT, fill=BOTH, expand=True, padx=10)

    def redraw_chart():
        category_totals = load_expense_category_totals()
        total_expenses = sum(category_totals.values())
        remaining = max(income - total_expenses, 0.0)
        chart_total = income if income >= total_expenses else total_expenses

        canvas.delete("all")
        for widget in legend_frame.winfo_children():
            widget.destroy()

        Label(
            legend_frame,
            text=f"Monthly Income: ${income:.2f}",
            font=("Arial", 16, "bold"),
            bg="#EAF4FF"
        ).pack(anchor="w", pady=5)

        if chart_total <= 0:
            canvas.create_oval(60, 60, 370, 370, fill="#D5DBDB", outline="#1F3A5F")
            Label(
                legend_frame,
                text="Enter income to begin.",
                font=("Arial", 14),
                bg="#EAF4FF"
            ).pack(anchor="w", pady=5)
        else:
            colors = ["#3498DB", "#E74C3C", "#F1C40F", "#9B59B6", "#1ABC9C", "#E67E22"]
            start_angle = 90

            for index, (category, amount) in enumerate(category_totals.items()):
                extent = amount / chart_total * 360
                color = colors[index % len(colors)]
                canvas.create_arc(
                    60, 60, 370, 370,
                    start=start_angle,
                    extent=extent,
                    fill=color,
                    outline="#FFFFFF",
                    width=2
                )
                start_angle += extent

                Label(
                    legend_frame,
                    text=f"{category}: ${amount:.2f}",
                    font=("Arial", 13),
                    fg=color,
                    bg="#EAF4FF"
                ).pack(anchor="w", pady=3)

            if remaining > 0:
                remaining_extent = remaining / chart_total * 360
                canvas.create_arc(
                    60, 60, 370, 370,
                    start=start_angle,
                    extent=remaining_extent,
                    fill="#58D68D",
                    outline="#FFFFFF",
                    width=2
                )
                Label(
                    legend_frame,
                    text=f"Remaining: ${remaining:.2f}",
                    font=("Arial", 13),
                    fg="#239B56",
                    bg="#EAF4FF"
                ).pack(anchor="w", pady=3)
            elif total_expenses > income:
                Label(
                    legend_frame,
                    text=f"Over budget: ${total_expenses - income:.2f}",
                    font=("Arial", 13, "bold"),
                    fg="#C0392B",
                    bg="#EAF4FF"
                ).pack(anchor="w", pady=3)

        Label(
            legend_frame,
            text=f"Total Expenses: ${total_expenses:.2f}",
            font=("Arial", 13, "bold"),
            bg="#EAF4FF"
        ).pack(anchor="w", pady=5)

        Button(
            legend_frame,
            text="Refresh Chart",
            font=("Arial", 12),
            command=redraw_chart
        ).pack(anchor="w", pady=10)

    def scheduled_refresh():
        if chart_window.winfo_exists():
            redraw_chart()
            chart_window.after(2000, scheduled_refresh)

    redraw_chart()
    chart_window.after(2000, scheduled_refresh)
>>>>>>> 2714b2ac931a04178d3a9947bfc18f08a1cf27d6

def expense_list():
    pass