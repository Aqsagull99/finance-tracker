import os
import questionary
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import ProgressBar
from features.transactions.transactions import get_transactions, format_money, EXPENSE_CATEGORIES

console = Console()

BUDGET_DB_PATH = "database/budgets.txt"

def get_budgets():
    """Reads all budgets from the database."""
    if not os.path.exists(BUDGET_DB_PATH):
        return {}
    
    budgets = {}
    with open(BUDGET_DB_PATH, "r") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split("|")
            if len(parts) == 2:
                budgets[parts[0]] = int(parts[1])
    return budgets

def save_budget(category, budget_paisa):
    """Saves or updates a budget for a category."""
    budgets = get_budgets()
    budgets[category] = budget_paisa
    
    os.makedirs(os.path.dirname(BUDGET_DB_PATH), exist_ok=True)
    with open(BUDGET_DB_PATH, "w") as f:
        for cat, amt in budgets.items():
            f.write(f"{cat}|{amt}\n")

def set_budget_flow():
    """Interactive flow to set a monthly budget."""
    console.print(Panel("[bold cyan]Set Monthly Budget[/bold cyan]", expand=False))
    
    category = questionary.select(
        "Select category to set budget for:",
        choices=EXPENSE_CATEGORIES
    ).ask()
    
    if category is None: return

    amount_str = questionary.text(
        f"Enter monthly budget for {category} (e.g. 5000):",
        validate=lambda text: True if text.replace('.','',1).isdigit() and float(text) > 0 else "Enter a positive number"
    ).ask()
    
    if amount_str is None: return
    budget_paisa = int(float(amount_str) * 100)
    
    save_budget(category, budget_paisa)
    console.print(f"[bold green]Budget for {category} set to {format_money(budget_paisa)}![/bold green]")
    questionary.press_any_key_to_continue().ask()

def list_budgets_flow():
    """Displays budget vs actual spending table."""
    budgets = get_budgets()
    transactions = get_transactions()
    current_month = datetime.now().strftime("%Y-%m")
    
    # Calculate spending per category for current month
    spending = {cat: 0 for cat in EXPENSE_CATEGORIES}
    for t in transactions:
        if t['date'].startswith(current_month) and t['type'] == "Expense" and t['category'] in spending:
            spending[t['category']] += t['amount_paisa']
            
    if not budgets:
        console.print("[yellow]No budgets set yet.[/yellow]")
        questionary.press_any_key_to_continue().ask()
        return

    table = Table(title=f"Budget vs Spending ({datetime.now().strftime('%B %Y')})")
    table.add_column("Category", style="cyan")
    table.add_column("Budget", justify="right")
    table.add_column("Spent", justify="right")
    table.add_column("Remaining", justify="right")
    table.add_column("Utilization", justify="center")
    table.add_column("Status")

    for cat, budget in budgets.items():
        spent = spending.get(cat, 0)
        remaining = budget - spent
        utilization = (spent / budget) * 100 if budget > 0 else 0
        
        # Color logic
        if utilization < 70:
            color = "green"
            status = "OK"
        elif utilization <= 100:
            color = "yellow"
            status = "Warning"
        else:
            color = "red"
            status = "OVER"
            
        remaining_str = format_money(remaining) if remaining >= 0 else f"-{format_money(abs(remaining))}"
        
        table.add_row(
            cat,
            format_money(budget),
            format_money(spent),
            f"[{color}]{remaining_str}[/{color}]",
            f"{utilization:.1f}%",
            f"[{color}]{status}[/{color}]"
        )

    console.print(table)
    questionary.press_any_key_to_continue().ask()

def budget_overview_flow():
    """Displays overall budget health."""
    budgets = get_budgets()
    transactions = get_transactions()
    current_month = datetime.now().strftime("%Y-%m")
    
    total_budget = sum(budgets.values())
    total_spent = sum(t['amount_paisa'] for t in transactions if t['date'].startswith(current_month) and t['type'] == "Expense")
    
    if total_budget == 0:
        console.print("[yellow]Please set budgets first to see overview.[/yellow]")
        questionary.press_any_key_to_continue().ask()
        return

    utilization = (total_spent / total_budget) * 100
    remaining = total_budget - total_spent
    color = "green" if utilization < 70 else "yellow" if utilization <= 100 else "red"

    console.print(Panel(
        f"[bold]Total Budget:[/bold] {format_money(total_budget)}\n"
        f"[bold]Total Spent:[/bold] {format_money(total_spent)}\n"
        f"[bold]Overall Remaining:[/bold] [{color}]{format_money(remaining)}[/{color}]\n"
        f"[bold]Utilization:[/bold] [{color}]{utilization:.1f}%[/{color}]",
        title="Monthly Budget Overview",
        expand=False
    ))
    
    over_budget = [cat for cat, b in budgets.items() if sum(t['amount_paisa'] for t in transactions if t['date'].startswith(current_month) and t['category'] == cat) > b]
    if over_budget:
        console.print(f"[bold red]Alert! You are over budget in: {', '.join(over_budget)}[/bold red]")
    
    questionary.press_any_key_to_continue().ask()

def budgets_menu():
    """Sub-menu for budget management."""
    while True:
        console.clear()
        choice = questionary.select(
            "Budgets & Alerts",
            choices=[
                "Set Monthly Budget",
                "View Budget Status",
                "Budget Overview",
                "Back to Main Menu"
            ]
        ).ask()

        if choice == "Set Monthly Budget":
            set_budget_flow()
        elif choice == "View Budget Status":
            list_budgets_flow()
        elif choice == "Budget Overview":
            budget_overview_flow()
        elif choice == "Back to Main Menu":
            break
