import os
import questionary
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

console = Console()

DB_PATH = "database/transactions.txt"

EXPENSE_CATEGORIES = ["Food", "Transport", "Shopping", "Bills", "Entertainment", "Health", "Other"]
INCOME_CATEGORIES = ["Salary", "Freelance", "Business", "Investment", "Gift", "Other"]

def format_money(paisa):
    """Formats paisa integer to Rs display string."""
    return f"Rs {paisa / 100:.2f}"

def parse_amount(amount_str):
    """Converts user input string to paisa integer."""
    try:
        # Handle decimal input
        amount_float = float(amount_str)
        if amount_float <= 0:
            return None
        return int(amount_float * 100)
    except ValueError:
        return None

def save_transaction(date, amount_paisa, category, trans_type, description):
    """Saves a single transaction to the database."""
    # Ensure database directory exists
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    with open(DB_PATH, "a") as f:
        f.write(f"{date}|{amount_paisa}|{category}|{trans_type}|{description}\n")

def get_transactions():
    """Reads all transactions from the database."""
    if not os.path.exists(DB_PATH):
        return []
    
    transactions = []
    with open(DB_PATH, "r") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split("|")
            if len(parts) == 5:
                transactions.append({
                    "date": parts[0],
                    "amount_paisa": int(parts[1]),
                    "category": parts[2],
                    "type": parts[3],
                    "description": parts[4]
                })
    return transactions

def add_transaction_flow(trans_type):
    """Interactive flow to add an expense or income."""
    categories = EXPENSE_CATEGORIES if trans_type == "Expense" else INCOME_CATEGORIES
    
    console.print(Panel(f"[bold cyan]Add New {trans_type}[/bold cyan]", expand=False))
    
    amount_str = questionary.text(
        f"Enter amount (e.g. 10.50):",
        validate=lambda text: True if parse_amount(text) is not None else "Please enter a positive number"
    ).ask()
    
    if amount_str is None: return # User cancelled
    amount_paisa = parse_amount(amount_str)
    
    category = questionary.select(
        "Select category:",
        choices=categories
    ).ask()
    
    if category is None: return
    
    description = questionary.text("Enter description:").ask()
    if description is None: return
    
    date_str = questionary.text(
        "Enter date (YYYY-MM-DD) [Leave blank for today]:",
        default=datetime.now().strftime("%Y-%m-%d"),
        validate=lambda text: True if datetime.strptime(text, "%Y-%m-%d") else "Format must be YYYY-MM-DD"
    ).ask()
    
    if date_str is None: return
    
    save_transaction(date_str, amount_paisa, category, trans_type, description)
    console.print(f"[bold green]Successfully added {trans_type} of {format_money(amount_paisa)}![/bold green]")
    questionary.press_any_key_to_continue().ask()

def list_transactions_flow():
    """Displays transactions in a Rich table."""
    transactions = get_transactions()
    
    if not transactions:
        console.print("[yellow]No transactions found.[/yellow]")
        questionary.press_any_key_to_continue().ask()
        return

    # Sort by date (newest first)
    transactions.sort(key=lambda x: x['date'], reverse=True)

    table = Table(title="Recent Transactions")
    table.add_column("Date", style="cyan")
    table.add_column("Type")
    table.add_column("Category", style="magenta")
    table.add_column("Description")
    table.add_column("Amount", justify="right")

    for t in transactions:
        color = "red" if t['type'] == "Expense" else "green"
        table.add_row(
            t['date'],
            f"[{color}]{t['type']}[/{color}]",
            t['category'],
            t['description'],
            f"[{color}]{format_money(t['amount_paisa'])}[/{color}]"
        )

    console.print(table)
    questionary.press_any_key_to_continue().ask()

def show_balance_flow():
    """Calculates and displays current month's balance."""
    transactions = get_transactions()
    current_month = datetime.now().strftime("%Y-%m")
    
    total_income = 0
    total_expense = 0
    
    for t in transactions:
        if t['date'].startswith(current_month):
            if t['type'] == "Income":
                total_income += t['amount_paisa']
            else:
                total_expense += t['amount_paisa']
    
    balance = total_income - total_expense
    balance_color = "green" if balance >= 0 else "red"
    
    summary_panel = Panel(
        f"[green]Total Income: {format_money(total_income)}[/green]\n"
        f"[red]Total Expense: {format_money(total_expense)}[/red]\n"
        f"---------------------------\n"
        f"[{balance_color}]Current Balance: {format_money(balance)}[/{balance_color}]",
        title=f"Balance Summary ({datetime.now().strftime('%B %Y')})",
        expand=False
    )
    
    console.print(summary_panel)
    questionary.press_any_key_to_continue().ask()

def transactions_menu():
    """Sub-menu for transaction management."""
    while True:
        console.clear()
        choice = questionary.select(
            "Transaction Management",
            choices=[
                "Add Expense",
                "Add Income",
                "List Transactions",
                "Show Balance",
                "Back to Main Menu"
            ]
        ).ask()

        if choice == "Add Expense":
            add_transaction_flow("Expense")
        elif choice == "Add Income":
            add_transaction_flow("Income")
        elif choice == "List Transactions":
            list_transactions_flow()
        elif choice == "Show Balance":
            show_balance_flow()
        elif choice == "Back to Main Menu":
            break
