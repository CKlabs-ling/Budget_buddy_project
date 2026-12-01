import os

# expense_data.txt lives in the project root (three folders up from this file:
# libary -> backend -> project root). Using one fixed path means the terminal
# app and the GUI always read and write the SAME file, no matter which folder
# you run them from.
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_FILE = os.path.join(PROJECT_ROOT, "expense_data.txt")


class Budget:
    def __init__(self, expense_type):
        self.expense_types = expense_type
        self.expenses_dict = {}

    # ------------------------------------------------------------------
    # Reading and writing the data file
    # ------------------------------------------------------------------
    @staticmethod
    def read_all_data():
        """Return everything in the data file as {category: {expense: cost}}."""
        all_data = {}
        current_category = None

        try:
            with open(DATA_FILE, "r") as data:
                lines = data.readlines()
        except FileNotFoundError:
            return all_data

        for line in lines:
            line = line.strip()

            if line == "":
                current_category = None

            elif ": $" not in line:
                current_category = line
                all_data.setdefault(current_category, {})

            elif current_category is not None:
                expense, cost = line.rsplit(": $", 1)
                try:
                    cost = float(cost)
                except ValueError:
                    continue  # skip a damaged line instead of crashing

                expenses = all_data[current_category]
                expenses[expense] = expenses.get(expense, 0) + cost

        return all_data

    @staticmethod
    def save_all_data(all_data):
        """Overwrite the data file with {category: {expense: cost}}."""
        with open(DATA_FILE, "w") as data:
            for category, expenses in all_data.items():
                data.write(f"{category}\n")

                for expense, cost in expenses.items():
                    data.write(f"{expense}: ${cost:.2f}\n")

                data.write("\n")

    @staticmethod
    def clean_name(name, what="Name"):
        """Strip spaces and make sure a name can be stored in the file safely."""
        name = name.strip()
        if name == "":
            raise ValueError(f"{what} cannot be empty.")
        if ": $" in name:
            raise ValueError(f"{what} cannot contain ': $'.")
        return name

    @classmethod
    def load_saved_categories(cls):
        """Return a list of Budget objects, one per saved category, with expenses loaded."""
        categories = []
        for category_name in cls.read_all_data():
            category = cls(category_name)
            category.load_from_file()
            categories.append(category)
        return categories

    def load_from_file(self):
        """Replace this category's expenses with what is saved in the file."""
        self.expenses_dict = Budget.read_all_data().get(self.expense_types, {})

    def write_to_file(self):
        """Save this category's expenses, keeping every other category as it is."""
        all_data = Budget.read_all_data()
        all_data[self.expense_types] = self.expenses_dict.copy()
        Budget.save_all_data(all_data)

    # ------------------------------------------------------------------
    # Actions shared by the terminal app and the GUI (no input()/print())
    # They raise ValueError with a friendly message when something is wrong.
    # ------------------------------------------------------------------
    def create(self):
        """Save this as a new, empty category."""
        self.expense_types = Budget.clean_name(self.expense_types, "Category name")

        all_data = Budget.read_all_data()
        if self.expense_types in all_data:
            raise ValueError(f"The category '{self.expense_types}' already exists!")

        self.expenses_dict = {}
        all_data[self.expense_types] = {}
        Budget.save_all_data(all_data)

    def add_expense_item(self, name, cost):
        """Add one expense (adds to the amount if the expense already exists)."""
        name = Budget.clean_name(name, "Expense name")

        try:
            cost = float(str(cost).strip().replace("$", "").replace(",", ""))
        except ValueError:
            raise ValueError("Cost must be a number, e.g. 10 or 12.50.")
        if cost < 0:
            raise ValueError("Cost cannot be negative.")

        self.load_from_file()  # start from what's saved so nothing is counted twice
        self.expenses_dict[name] = self.expenses_dict.get(name, 0) + cost
        self.write_to_file()

    def remove_expense_item(self, name):
        """Delete one expense. Returns True if it was found and deleted."""
        self.load_from_file()
        if name not in self.expenses_dict:
            return False

        del self.expenses_dict[name]
        self.write_to_file()
        return True

    def remove_category(self):
        """Delete this whole category. Returns True if it was found and deleted."""
        all_data = Budget.read_all_data()
        if self.expense_types not in all_data:
            return False

        del all_data[self.expense_types]
        Budget.save_all_data(all_data)
        return True

    def get_total(self):
        return sum(self.expenses_dict.values())

    # ------------------------------------------------------------------
    # Terminal-only methods (they use input() and print())
    # ------------------------------------------------------------------
    def add_expanse(self):
        while True:
            try:
                many_expense = int(input(f"How many {self.expense_types} expenses do you have? Enter an Integer:\n"))
                if many_expense < 0:
                    raise ValueError
                break
            except ValueError:
                print("**ERROR**\n---Try Again---\nEnter a whole number (0 or more):")

        print("Enter input expenses in \"Type Cost\" format for e.g, Milk 10: ")
        for i in range(many_expense):
            while True:
                try:
                    # rsplit keeps names with spaces together, e.g. "Ice cream 5"
                    name, cost = input(f"Expense #{i + 1}: ").rsplit(maxsplit=1)
                    self.add_expense_item(name, cost)
                    break
                except ValueError:
                    print("**ERROR**\nWRONG INPUT!!! Enter input expenses in \"Type Cost\" format for e.g, Milk 10:  ")

    def get_expanse(self):
        user_expenses_total = self.get_total()
        print(f"Total money you spent on {self.expense_types}: ${user_expenses_total:.2f} ")
        return user_expenses_total

    def get_expence_detail(self):
        for name, cost in self.expenses_dict.items():
            print(f"    {name}: ${cost:.2f}")

    def display_saved_expenses(self):
        self.load_from_file()

        print(f"\n{self.expense_types}:")

        if not self.expenses_dict:
            print("    No expenses recorded yet.")
        else:
            self.get_expence_detail()
            print(f"    Total: ${self.get_total():.2f}")

    def delete_category(self):
        if self.remove_category():
            print(f"{self.expense_types} category deleted successfully!")
            return True

        print("Category not found.")
        return False

    def delete_expense(self):
        self.load_from_file()

        if not self.expenses_dict:
            print("No expenses available in this category.")
            return

        print(f"\nExpenses in {self.expense_types}:")

        expense_list = list(self.expenses_dict.keys())

        for i, expense in enumerate(expense_list):
            print(f"{i + 1}. {expense}: ${self.expenses_dict[expense]:.2f}")

        try:
            selection = int(input("Select an expense to delete: "))

            if 1 <= selection <= len(expense_list):
                selected_expense = expense_list[selection - 1]
                self.remove_expense_item(selected_expense)
                print(f"{selected_expense} deleted successfully!")
            else:
                print("Invalid expense number.")

        except ValueError:
            print("Invalid input. Please enter a valid expense number.")