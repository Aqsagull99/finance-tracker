import questionary
from datetime import datetime, timedelta
from collections import defaultdict
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.columns import Columns
from features.transactions.transactions import get_transactions, format_money
from features.budgets.budgets import get_budgets

console = Console()

def get_monthly_summary(transactions, month_str):
    """Aggregates data for a specific month (YYYY-MM)."""
    summary = {
        "income": 0,
        "expense": 0,
        "by_category": defaultdict(int),
        "by_source": defaultdict(int),
        "count": 0
    }
    
    for t in transactions:
        if t['date'].startswith(month_str):
            amount = t['amount_paisa']
            summary["count"] += 1
            if t['type'] == "Income":
                summary["income"] += amount
                summary["by_source"][t['category']] += amount
            else:
                summary["expense"] += amount
                summary["by_category"][t['category']] += amount
    return summary

def draw_ascii_bar(percentage, width=20):
    filled = int((percentage / 100) * width)
    return "█" * filled + "░" * (width - filled)

def show_spending_analysis():
    transactions = get_transactions()
    current_month = datetime.now().strftime("%Y-%m")
    summary = get_monthly_summary(transactions, current_month)
    
    if summary["expense"] == 0:
        console.print("[yellow]No expenses found for this month.[/yellow]")
        return

    console.print(Panel(f"[bold cyan]Spending Analysis - {datetime.now().strftime('%B %Y')}[/bold cyan]", expand=False))
    
    # Category Breakdown
    table = Table(title="Spending by Category", box=None)
    table.add_column("Category")
    table.add_column("Amount", justify="right")
    table.add_column("Percentage")
    table.add_column("Bar")

    sorted_cats = sorted(summary["by_category"].items(), key=lambda x: x[1], reverse=True)
    for cat, amt in sorted_cats:
        perc = (amt / summary["expense"]) * 100
        table.add_row(cat, format_money(amt), f"{perc:.1f}%", draw_ascii_bar(perc))
    
    console.print(table)
    
    # Burn Rate
    days_passed = datetime.now().day
    burn_rate = summary["expense"] / days_passed
    console.print(f"\n[bold]Average Daily Burn Rate:[/bold] {format_money(burn_rate)}")
    
    questionary.press_any_key_to_continue().ask()

def show_health_score():
    transactions = get_transactions()
    budgets = get_budgets()
    current_month = datetime.now().strftime("%Y-%m")
    summary = get_monthly_summary(transactions, current_month)
    
    if summary["income"] == 0 and summary["expense"] == 0:
        console.print("[yellow]Not enough data to calculate health score.[/yellow]")
        return

    # 1. Savings Rate (30 points)
    savings = summary["income"] - summary["expense"]
    savings_rate = (savings / summary["income"] * 100) if summary["income"] > 0 else 0
    s_score = min(30, max(0, int(savings_rate / 2))) # 60% savings rate = 30 pts
    
    # 2. Budget Adherence (25 points)
    over_count = 0
    for cat, b_amt in budgets.items():
        if summary["by_category"][cat] > b_amt:
            over_count += 1
    b_score = max(0, 25 - (over_count * 5))
    
    # 3. Income vs Expense Ratio (25 points)
    ratio = (summary["expense"] / summary["income"]) if summary["income"] > 0 else 2
    r_score = max(0, int(25 * (1 - ratio))) if ratio < 1 else 0
    if ratio < 0.5: r_score = 25
    elif ratio < 0.8: r_score = 15
    
    # 4. Data consistency (20 points - simplified debt/mgmt)
    d_score = 20 if summary["count"] > 5 else 10
    
    total_score = s_score + b_score + r_score + d_score
    
    color = "green" if total_score > 70 else "yellow" if total_score > 40 else "red"
    
    score_panel = Panel(
        f"[{color}][bold size=20]Score: {total_score}/100[/bold][/]\n\n"
        f"Savings Rate Score: {s_score}/30\n"
        f"Budget Adherence: {b_score}/25\n"
        f"Expense Ratio: {r_score}/25\n"
        f"Data Consistency: {d_score}/20",
        title="Financial Health Score",
        expand=False
    )
    
    console.print(score_panel)
    
    if total_score < 50:
        console.print("[red]Advice: Reduce non-essential spending and stick to your budgets![/red]")
    elif total_score < 80:
        console.print("[yellow]Advice: Good job! Try to increase your savings rate to 20% or more.[/yellow]")
    else:
        console.print("[green]Advice: Excellent financial health! Keep up the great work.[/green]")
        
    questionary.press_any_key_to_continue().ask()

def analytics_menu():
    while True:
        console.clear()
        choice = questionary.select(
            "Financial Analytics",
            choices=[
                "Spending Analysis",
                "Financial Health Score",
                "Back to Main Menu"
            ]
        ).ask()

        if choice == "Spending Analysis":
            show_spending_analysis()
        elif choice == "Financial Health Score":
            show_health_score()
        elif choice == "Back to Main Menu":
            break
