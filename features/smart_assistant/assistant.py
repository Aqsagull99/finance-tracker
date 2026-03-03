import os
import questionary
from datetime import datetime
import calendar
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from features.transactions.transactions import get_transactions, format_money, EXPENSE_CATEGORIES
from features.budgets.budgets import get_budgets

console = Console()

GOALS_DB_PATH = "database/goals.txt"

def get_goals():
    if not os.path.exists(GOALS_DB_PATH):
        return []
    goals = []
    with open(GOALS_DB_PATH, "r") as f:
        for line in f:
            parts = line.strip().split("|")
            if len(parts) == 3:
                goals.append({"name": parts[0], "target": int(parts[1]), "current": int(parts[2])})
    return goals

def save_goal(name, target, current=0):
    os.makedirs(os.path.dirname(GOALS_DB_PATH), exist_ok=True)
    with open(GOALS_DB_PATH, "a") as f:
        f.write(f"{name}|{target}|{current}\n")

def daily_check():
    transactions = get_transactions()
    budgets = get_budgets()
    today_str = datetime.now().strftime("%Y-%m-%d")
    current_month = datetime.now().strftime("%Y-%m")
    
    today_spending = sum(t['amount_paisa'] for t in transactions if t['date'] == today_str and t['type'] == "Expense")
    
    total_monthly_budget = sum(budgets.values())
    days_in_month = calendar.monthrange(datetime.now().year, datetime.now().month)[1]
    daily_budget = total_monthly_budget / days_in_month if total_monthly_budget > 0 else 0
    
    status_icon = "✅" if today_spending <= daily_budget else "⚠️"
    
    console.print(Panel(
        f"[bold]Today's Spending:[/bold] {format_money(today_spending)}\n"
        f"[bold]Daily Budget Limit:[/bold] {format_money(daily_budget)} {status_icon}\n"
        f"[bold]Remaining for Today:[/bold] {format_money(max(0, daily_budget - today_spending))}",
        title=f"📊 Daily Financial Check ({today_str})",
        expand=False
    ))

    # Quick Alerts
    alerts = []
    month_spending = {}
    for t in transactions:
        if t['date'].startswith(current_month) and t['type'] == "Expense":
            cat = t['category']
            month_spending[cat] = month_spending.get(cat, 0) + t['amount_paisa']
            if t['amount_paisa'] > 500000: # Rs 5000
                alerts.append(f"• Large transaction detected: {format_money(t['amount_paisa'])} ({cat})")

    for cat, b_amt in budgets.items():
        spent = month_spending.get(cat, 0)
        util = (spent / b_amt * 100) if b_amt > 0 else 0
        if util >= 80:
            alerts.append(f"• [yellow]{cat}[/yellow] category at {util:.1f}% budget ({format_money(spent)} / {format_money(b_amt)})")

    if alerts:
        console.print("[bold red]⚠️ Alerts:[/bold red]")
        for a in alerts:
            console.print(a)
    
    # Quick Tip
    tips = [
        "Consider moving Rs 500 to savings today.",
        "Meal prep for the next 3 days to save on Food expenses.",
        "Check for unused subscriptions to cancel.",
        "Wait 24 hours before making any non-essential purchase."
    ]
    import random
    console.print(f"\n[bold cyan]💡 Tip:[/bold cyan] {random.choice(tips)}")
    questionary.press_any_key_to_continue().ask()

def smart_recommendations():
    transactions = get_transactions()
    budgets = get_budgets()
    current_month = datetime.now().strftime("%Y-%m")
    
    income = sum(t['amount_paisa'] for t in transactions if t['date'].startswith(current_month) and t['type'] == "Income")
    expense = sum(t['amount_paisa'] for t in transactions if t['date'].startswith(current_month) and t['type'] == "Expense")
    
    recs = []
    
    if not budgets:
        recs.append("• [yellow]Set budgets[/yellow] for better control over your spending.")
    
    if income > 0:
        savings_rate = (income - expense) / income * 100
        if savings_rate < 20:
            recs.append("• Low savings rate! Try the [bold]50/30/20 rule[/bold] (Needs/Wants/Savings).")
    
    # Emergency Fund check
    goals = get_goals()
    e_fund = next((g for g in goals if "Emergency" in g['name']), None)
    if not e_fund:
        recs.append("• Build a [bold]3-month emergency fund[/bold] for financial stability.")
    
    # Category overspending
    month_spending = {}
    for t in transactions:
        if t['date'].startswith(current_month) and t['type'] == "Expense":
            month_spending[t['category']] = month_spending.get(t['category'], 0) + t['amount_paisa']
            
    for cat, b_amt in budgets.items():
        if month_spending.get(cat, 0) > b_amt:
            recs.append(f"• Reduce [red]{cat}[/red] spending by 20% next month to stay on track.")

    console.print(Panel(
        "\n".join(recs) if recs else "• You're doing great! Keep it up and increase your savings goal.",
        title="🧠 Smart Recommendations",
        expand=False
    ))
    questionary.press_any_key_to_continue().ask()

def savings_opportunities():
    transactions = get_transactions()
    current_month = datetime.now().strftime("%Y-%m")
    
    # Calculate average category spending
    cat_spending = {cat: [] for cat in EXPENSE_CATEGORIES}
    for t in transactions:
        if t['type'] == "Expense":
            cat_spending[t['category']].append(t['amount_paisa'])
    
    console.print(Panel("[bold cyan]Savings Opportunities Analysis[/bold cyan]", expand=False))
    
    table = Table(title="Potential Savings", box=None)
    table.add_column("Category")
    table.add_column("Current Month")
    table.add_column("Avg Monthly")
    table.add_column("Action")

    for cat in EXPENSE_CATEGORIES:
        this_month = sum(t['amount_paisa'] for t in transactions if t['date'].startswith(current_month) and t['category'] == cat)
        all_time = cat_spending[cat]
        if not all_time: continue
        
        avg = sum(all_time) / len(set(t['date'][:7] for t in transactions if t['category'] == cat))
        
        if this_month > avg * 1.1: # 10% above average
            savings_potential = this_month - avg
            table.add_row(cat, format_money(this_month), format_money(avg), f"[yellow]Save {format_money(savings_potential)}[/yellow]")

    if table.row_count > 0:
        console.print(table)
        console.print("\n[bold]What if scenario:[/bold] If you reduced spending to category averages, you could save [green]extra money[/green] this month!")
    else:
        console.print("[green]Your spending is well-optimized across all categories![/green]")
    
    questionary.press_any_key_to_continue().ask()

def goals_progress():
    goals = get_goals()
    if not goals:
        console.print("[yellow]No goals set. Let's add one![/yellow]")
        name = questionary.text("Goal Name (e.g. Emergency Fund):").ask()
        target_str = questionary.text("Target Amount (Rs):").ask()
        if name and target_str:
            save_goal(name, int(float(target_str) * 100))
        return

    console.print("[bold]🎯 Goals Progress:[/bold]")
    for g in goals:
        perc = (g['current'] / g['target'] * 100) if g['target'] > 0 else 0
        filled = int(perc / 10)
        bar = "█" * filled + "░" * (10 - filled)
        console.print(f"{g['name']}\n[{bar}] {perc:.1f}% ({format_money(g['current'])} / {format_money(g['target'])})")
    
    if questionary.confirm("Update goal progress?").ask():
        goal_names = [g['name'] for g in goals]
        selected = questionary.select("Select goal to update:", choices=goal_names).ask()
        amount_str = questionary.text("Enter amount to add (Rs):").ask()
        if selected and amount_str:
            # Update goal (simplified rewrite)
            new_goals = []
            for g in goals:
                if g['name'] == selected:
                    g['current'] += int(float(amount_str) * 100)
                new_goals.append(g)
            with open(GOALS_DB_PATH, "w") as f:
                for g in new_goals:
                    f.write(f"{g['name']}|{g['target']}|{g['current']}\n")
            console.print("[green]Goal updated![/green]")
            
    questionary.press_any_key_to_continue().ask()

def assistant_menu():
    while True:
        console.clear()
        choice = questionary.select(
            "Smart Financial Assistant",
            choices=[
                "Daily Financial Check",
                "Smart Recommendations",
                "Savings Opportunities",
                "Goals Progress",
                "Back to Main Menu"
            ]
        ).ask()

        if choice == "Daily Financial Check":
            daily_check()
        elif choice == "Smart Recommendations":
            smart_recommendations()
        elif choice == "Savings Opportunities":
            savings_opportunities()
        elif choice == "Goals Progress":
            goals_progress()
        elif choice == "Back to Main Menu":
            break
