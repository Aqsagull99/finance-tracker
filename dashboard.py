import streamlit as st
import pandas as pd
from datetime import datetime
from features.transactions.transactions import get_transactions, format_money
from features.budgets.budgets import get_budgets

# Page Configuration
st.set_page_config(page_title="Personal Finance Dashboard", page_icon="💰", layout="wide")

# Custom CSS for Professional SaaS Polish
st.markdown("""
<style>
    /* Main Background */
    .stApp {
        background-color: #F5F1E8;
        color: #2E2E2E;
        font-family: 'Inter', 'Segoe UI', sans-serif;
    }

    /* Card Styling */
    .card {
        background-color: #F0E9DC;
        padding: 24px;
        border-radius: 16px;
        box-shadow: 0 4px 12px rgba(46, 46, 46, 0.05);
        margin-bottom: 24px;
        border: 1px solid #B7B09C;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .card:hover {
        transform: translateY(-4px);
        box-shadow: 0 8px 16px rgba(46, 46, 46, 0.1);
    }

    /* Typography */
    .balance-label {
        font-size: 1.1rem;
        color: #7A7466;
        text-align: center;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .balance-value {
        font-size: 3rem;
        font-weight: 800;
        text-align: center;
        margin: 10px 0;
        color: #2E2E2E;
    }

    /* Income & Expenses */
    .income-text { color: #1B5E20; font-weight: bold; font-size: 1.4rem; }
    .expense-text { color: #8B1E3F; font-weight: bold; font-size: 1.4rem; }
    
    /* Progress Bars */
    .stProgress > div > div > div {
        background-color: #1B5E20; /* Default green */
        border-radius: 10px;
    }
    
    /* Responsive Layout */
    .main-container {
        max-width: 1200px;
        margin: 0 auto;
    }

    /* Hide Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# Data Loading
def load_data():
    transactions = get_transactions()
    budgets = get_budgets()
    return transactions, budgets

transactions, budgets = load_data()
df = pd.DataFrame(transactions)
current_month = datetime.now().strftime("%Y-%m")

# Main Container
st.markdown('<div class="main-container">', unsafe_allow_html=True)

# 1. Header
st.title("💰 Financial Insights Dashboard")
st.write(f"Showing overview for **{datetime.now().strftime('%B %Y')}**")

# 2. Balance Section
if not df.empty:
    month_df = df[df['date'].str.startswith(current_month)]
    total_income = month_df[month_df['type'] == 'Income']['amount_paisa'].sum()
    total_expense = month_df[month_df['type'] == 'Expense']['amount_paisa'].sum()
    balance = total_income - total_expense

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown(f"""
        <div class="card">
            <div class="balance-label">Total Balance</div>
            <div class="balance-value">Rs {balance/100:,.2f}</div>
            <div style="display: flex; justify-content: space-around; margin-top: 20px;">
                <div style="text-align: center;">
                    <div style="color: #7A7466; font-size: 0.9rem;">INCOME</div>
                    <div class="income-text">+Rs {total_income/100:,.2f}</div>
                </div>
                <div style="text-align: center;">
                    <div style="color: #7A7466; font-size: 0.9rem;">EXPENSES</div>
                    <div class="expense-text">-Rs {total_expense/100:,.2f}</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

# 3. Budget Status Section
st.subheader("📊 Budget Progress")
if budgets:
    # Calculate current month spending per category
    cat_spending = month_df[month_df['type'] == 'Expense'].groupby('category')['amount_paisa'].sum()
    
    # Split budgets into two columns for clean layout
    cols = st.columns(2)
    for i, (cat, b_amt) in enumerate(budgets.items()):
        spent = cat_spending.get(cat, 0)
        perc = min(100.0, (spent / b_amt * 100)) if b_amt > 0 else 0
        
        # Color Logic
        bar_color = "#1B5E20" # Forest Green
        if perc >= 100: bar_color = "#8B1E3F" # Deep Red
        elif perc >= 70: bar_color = "#C05621" # Burnt Orange
        
        with cols[i % 2]:
            st.markdown(f"""
            <div class="card" style="padding: 16px; margin-bottom: 12px;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="font-weight: bold; font-size: 1.1rem;">{cat}</span>
                    <span style="color: {bar_color}; font-weight: bold;">{perc:.1f}%</span>
                </div>
                <div style="font-size: 0.9rem; color: #7A7466; margin-bottom: 8px;">
                    Spent {format_money(spent)} of {format_money(b_amt)}
                </div>
            </div>
            """, unsafe_allow_html=True)
            st.progress(perc / 100)
else:
    st.info("No budgets set yet. Configure them in the CLI!")

# 4. Recent Transactions Table
st.subheader("📋 Recent Transactions")
if not df.empty:
    # Display last 10
    recent_df = df.sort_values(by='date', ascending=False).head(10).copy()
    
    # Formatting for display
    recent_df['amount_paisa'] = recent_df['amount_paisa'].apply(lambda x: f"Rs {x/100:,.2f}")
    recent_df.rename(columns={
        'date': 'Date',
        'type': 'Type',
        'category': 'Category',
        'description': 'Description',
        'amount_paisa': 'Amount'
    }, inplace=True)
    
    # Styled dataframe
    st.table(recent_df)
else:
    st.info("No transactions recorded yet.")

st.markdown('</div>', unsafe_allow_html=True)
