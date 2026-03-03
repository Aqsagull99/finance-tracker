import os
import csv
import json
import shutil
import questionary
from datetime import datetime
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from features.transactions.transactions import get_transactions, format_money, save_transaction
from features.budgets.budgets import get_budgets

console = Console()

BACKUP_DIR = "backups"
EXPORT_DIR = "exports"

def export_to_csv():
    transactions = get_transactions()
    if not transactions:
        console.print("[yellow]No transactions to export.[/yellow]")
        return

    os.makedirs(EXPORT_DIR, exist_ok=True)
    filename = f"transactions_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    filepath = os.path.join(EXPORT_DIR, filename)

    with open(filepath, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=["date", "amount_paisa", "category", "type", "description"])
        writer.writeheader()
        writer.writerows(transactions)

    console.print(f"[bold green]Successfully exported {len(transactions)} transactions to {filepath}[/bold green]")
    questionary.press_any_key_to_continue().ask()

def export_monthly_report_json():
    transactions = get_transactions()
    budgets = get_budgets()
    current_month = datetime.now().strftime("%Y-%m")
    
    # Filter current month data
    month_trans = [t for t in transactions if t['date'].startswith(current_month)]
    month_expense = sum(int(t['amount_paisa']) for t in month_trans if t['type'] == "Expense")
    month_income = sum(int(t['amount_paisa']) for t in month_trans if t['type'] == "Income")
    
    report = {
        "report_metadata": {
            "month": current_month,
            "generated_at": datetime.now().isoformat()
        },
        "summary": {
            "total_income": month_income,
            "total_expense": month_expense,
            "net_savings": month_income - month_expense
        },
        "budgets": budgets,
        "transactions": month_trans
    }

    os.makedirs(EXPORT_DIR, exist_ok=True)
    filename = f"monthly_report_{current_month}_{datetime.now().strftime('%H%M%S')}.json"
    filepath = os.path.join(EXPORT_DIR, filename)

    with open(filepath, 'w') as f:
        json.dump(report, f, indent=4)

    console.print(f"[bold green]Monthly report exported to {filepath}[/bold green]")
    questionary.press_any_key_to_continue().ask()

def import_from_csv():
    console.print(Panel("[bold cyan]Import Transactions from CSV[/bold cyan]", expand=False))
    filepath = questionary.text("Enter path to CSV file:").ask()
    
    if not filepath or not os.path.exists(filepath):
        console.print("[red]Invalid file path.[/red]")
        questionary.press_any_key_to_continue().ask()
        return

    try:
        new_transactions = []
        with open(filepath, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Basic validation
                if all(k in row for k in ["date", "amount_paisa", "category", "type", "description"]):
                    new_transactions.append(row)
        
        if not new_transactions:
            console.print("[yellow]No valid transactions found in CSV.[/yellow]")
            return

        # Check for duplicates (simplified check)
        existing = get_transactions()
        to_import = []
        duplicates = 0
        
        for nt in new_transactions:
            is_dup = any(t['date'] == nt['date'] and 
                         int(t['amount_paisa']) == int(nt['amount_paisa']) and 
                         t['description'] == nt['description'] 
                         for t in existing)
            if is_dup:
                duplicates += 1
            else:
                to_import.append(nt)

        console.print(f"Found {len(new_transactions)} transactions ({duplicates} duplicates skipped).")
        
        if to_import and questionary.confirm(f"Import {len(to_import)} new transactions?").ask():
            for nt in to_import:
                save_transaction(nt['date'], int(nt['amount_paisa']), nt['category'], nt['type'], nt['description'])
            console.print(f"[bold green]Successfully imported {len(to_import)} transactions![/bold green]")
        
    except Exception as e:
        console.print(f"[red]Error during import: {str(e)}[/red]")
    
    questionary.press_any_key_to_continue().ask()

def create_backup():
    os.makedirs(BACKUP_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = os.path.join(BACKUP_DIR, f"finance_backup_{timestamp}")
    
    # Create temporary directory for backup
    temp_dir = "temp_backup"
    os.makedirs(temp_dir, exist_ok=True)
    
    if os.path.exists("database"):
        shutil.copytree("database", os.path.join(temp_dir, "database"), dirs_exist_ok=True)
    
    # Compress the backup
    shutil.make_archive(backup_path, 'zip', temp_dir)
    shutil.rmtree(temp_dir)
    
    # Clean up old backups (keep last 10)
    all_backups = sorted([os.path.join(BACKUP_DIR, f) for f in os.listdir(BACKUP_DIR) if f.endswith('.zip')])
    if len(all_backups) > 10:
        for old in all_backups[:-10]:
            os.remove(old)

    console.print(f"[bold green]Backup created: {backup_path}.zip[/bold green]")
    questionary.press_any_key_to_continue().ask()

def validate_data_integrity():
    transactions = get_transactions()
    issues = []
    
    for i, t in enumerate(transactions):
        # Basic validation
        if not t.get('date') or not t.get('amount_paisa') or not t.get('type'):
            issues.append(f"Row {i+1}: Missing critical data")
        
        try:
            datetime.strptime(t['date'], "%Y-%m-%d")
        except:
            issues.append(f"Row {i+1}: Invalid date format ({t['date']})")
            
        if not isinstance(t['amount_paisa'], int) or t['amount_paisa'] < 0:
            issues.append(f"Row {i+1}: Invalid amount ({t['amount_paisa']})")

    if issues:
        console.print(Panel("\n".join(issues), title="[bold red]Data Integrity Issues Found[/bold red]"))
    else:
        console.print("[bold green]Data integrity check passed! No issues found.[/bold green]")
    
    questionary.press_any_key_to_continue().ask()

def data_management_menu():
    while True:
        console.clear()
        choice = questionary.select(
            "Data Management & Export",
            choices=[
                "Export Transactions to CSV",
                "Export Monthly Report (JSON)",
                "Import Transactions (CSV)",
                "Create System Backup",
                "Validate Data Integrity",
                "Back to Main Menu"
            ]
        ).ask()

        if choice == "Export Transactions to CSV":
            export_to_csv()
        elif choice == "Export Monthly Report (JSON)":
            export_monthly_report_json()
        elif choice == "Import Transactions (CSV)":
            import_from_csv()
        elif choice == "Create System Backup":
            create_backup()
        elif choice == "Validate Data Integrity":
            validate_data_integrity()
        elif choice == "Back to Main Menu":
            break
