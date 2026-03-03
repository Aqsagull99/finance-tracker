import questionary
from rich.console import Console
from rich.panel import Panel
from features.transactions.transactions import transactions_menu
from features.budgets.budgets import budgets_menu
from features.analytics.financial_analytics import analytics_menu
from features.smart_assistant.assistant import assistant_menu
from features.data_management.data_management import data_management_menu

console = Console()

def main_menu():
    while True:
        console.clear()
        console.print(Panel("[bold cyan]Personal Finance Tracker CLI[/bold cyan]", expand=False))
        
        choice = questionary.select(
            "What would you like to do?",
            choices=[
                "Manage Transactions",
                "Budgets & Alerts",
                "Financial Analytics",
                "Smart Assistant",
                "Export Data",
                "Exit"
            ]
        ).ask()

        if choice == "Manage Transactions":
            transactions_menu()
        elif choice == "Budgets & Alerts":
            budgets_menu()
        elif choice == "Financial Analytics":
            analytics_menu()
        elif choice == "Smart Assistant":
            assistant_menu()
        elif choice == "Export Data":
            data_management_menu()
        elif choice == "Exit":
            console.print("[bold green]Goodbye![/bold green]")
            break

if __name__ == "__main__":
    main_menu()
