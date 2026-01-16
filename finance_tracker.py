#!/usr/bin/env python3
"""
Personal Finance Tracker with Budget Insights
A comprehensive tool for tracking expenses, setting budgets, and gaining financial insights
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import json
import csv
import os
from datetime import datetime, timedelta
from calendar import monthrange
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np
from collections import defaultdict
import re
from pathlib import Path

# ============================================
# DATABASE SETUP
# ============================================

class DatabaseManager:
    def __init__(self):
        self.db_name = "finance_tracker.db"
        self.init_database()
        
    def init_database(self):
        """Initialize the SQLite database with required tables"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Expenses table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL,
                description TEXT,
                payment_method TEXT DEFAULT 'Cash'
            )
        ''')
        
        # Budgets table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS budgets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL UNIQUE,
                monthly_limit REAL NOT NULL,
                created_date TEXT NOT NULL
            )
        ''')
        
        # Bills table (for reminders)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bills (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                amount REAL NOT NULL,
                due_day INTEGER NOT NULL,
                category TEXT NOT NULL,
                is_active INTEGER DEFAULT 1
            )
        ''')
        
        # Savings goals table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS savings_goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                target_amount REAL NOT NULL,
                current_amount REAL DEFAULT 0,
                target_date TEXT,
                created_date TEXT NOT NULL
            )
        ''')
        
        # Income table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS income (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                source TEXT NOT NULL,
                amount REAL NOT NULL,
                description TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def execute_query(self, query, params=()):
        """Execute a query and return results"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute(query, params)
        
        if query.strip().upper().startswith('SELECT'):
            result = cursor.fetchall()
        else:
            conn.commit()
            result = None
        
        conn.close()
        return result

# ============================================
# MAIN APPLICATION
# ============================================

class FinanceTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Personal Finance Tracker with Budget Insights")
        self.root.geometry("1200x800")
        self.root.configure(bg="#f0f2f5")
        
        # Initialize database manager
        self.db = DatabaseManager()
        
        # Load categories
        self.categories = [
            "Food & Dining", "Transportation", "Shopping", 
            "Entertainment", "Bills & Utilities", "Healthcare",
            "Education", "Personal Care", "Travel", "Other"
        ]
        
        # Payment methods
        self.payment_methods = ["Cash", "Credit Card", "Debit Card", "Bank Transfer", "Mobile Payment"]
        
        # Initialize variables
        self.current_month = datetime.now().month
        self.current_year = datetime.now().year
        
        # Color scheme
        self.colors = {
            "primary": "#4a6fa5",
            "secondary": "#166088",
            "accent": "#49BEAA",
            "background": "#f0f2f5",
            "card_bg": "#ffffff",
            "text": "#333333"
        }
        
        # Set style
        self.setup_styles()
        
        # Build UI
        self.create_widgets()
        
        # Load initial data
        self.load_data()
        
        # Check for bill reminders
        self.check_bill_reminders()
    
    def setup_styles(self):
        """Configure ttk styles"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors
        style.configure("Primary.TFrame", background=self.colors["primary"])
        style.configure("Secondary.TFrame", background=self.colors["secondary"])
        style.configure("Card.TFrame", background=self.colors["card_bg"])
        
        style.configure("Primary.TLabel", background=self.colors["primary"], foreground="white", font=("Arial", 10, "bold"))
        style.configure("Secondary.TLabel", background=self.colors["secondary"], foreground="white")
        style.configure("Title.TLabel", background=self.colors["background"], foreground=self.colors["primary"], font=("Arial", 16, "bold"))
        style.configure("Card.TLabel", background=self.colors["card_bg"], foreground=self.colors["text"])
        
        style.configure("Primary.TButton", background=self.colors["primary"], foreground="white", font=("Arial", 10))
        style.map("Primary.TButton",
                  background=[('active', self.colors["secondary"])])
        
        style.configure("Accent.TButton", background=self.colors["accent"], foreground="white", font=("Arial", 10))
        style.map("Accent.TButton",
                  background=[('active', '#3da893')])
        
        style.configure("Treeview", background=self.colors["card_bg"], fieldbackground=self.colors["card_bg"])
        style.configure("Treeview.Heading", background=self.colors["primary"], foreground="white", font=("Arial", 10, "bold"))
    
    def create_widgets(self):
        """Create the main application widgets"""
        # Main container
        main_container = ttk.Frame(self.root, style="Card.TFrame")
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Header
        header_frame = ttk.Frame(main_container, style="Primary.TFrame", height=80)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        header_frame.pack_propagate(False)
        
        title_label = ttk.Label(header_frame, text="💰 Personal Finance Tracker", style="Primary.TLabel", font=("Arial", 20, "bold"))
        title_label.pack(side=tk.LEFT, padx=20, pady=20)
        
        # Date display
        current_date = datetime.now().strftime("%B %d, %Y")
        date_label = ttk.Label(header_frame, text=f"📅 {current_date}", style="Primary.TLabel")
        date_label.pack(side=tk.RIGHT, padx=20, pady=20)
        
        # Main content area with tabs
        self.notebook = ttk.Notebook(main_container)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Create tabs
        self.create_dashboard_tab()
        self.create_expense_tab()
        self.create_budget_tab()
        self.create_insights_tab()
        self.create_bills_tab()
        self.create_savings_tab()
        self.create_receipt_parser_tab()
        self.create_export_tab()
        
        # Status bar
        self.status_bar = ttk.Frame(main_container, style="Secondary.TFrame", height=30)
        self.status_bar.pack(fill=tk.X, pady=(10, 0))
        self.status_bar.pack_propagate(False)
        
        self.status_label = ttk.Label(self.status_bar, text="Ready", style="Secondary.TLabel")
        self.status_label.pack(side=tk.LEFT, padx=10, pady=5)
        
        # Quick stats in status bar
        today_expenses = self.get_today_expenses()
        monthly_expenses = self.get_monthly_expenses()
        self.stats_label = ttk.Label(self.status_bar, 
                                     text=f"Today: ${today_expenses:.2f} | This Month: ${monthly_expenses:.2f}", 
                                     style="Secondary.TLabel")
        self.stats_label.pack(side=tk.RIGHT, padx=10, pady=5)
    
    def create_dashboard_tab(self):
        """Create the dashboard tab with overview"""
        dashboard_frame = ttk.Frame(self.notebook, style="Card.TFrame")
        self.notebook.add(dashboard_frame, text="📊 Dashboard")
        
        # Top summary frame
        summary_frame = ttk.Frame(dashboard_frame, style="Card.TFrame")
        summary_frame.pack(fill=tk.X, padx=20, pady=20)
        
        # Current month label
        month_year = datetime.now().strftime("%B %Y")
        month_label = ttk.Label(summary_frame, text=f"📅 {month_year}", 
                                style="Title.TLabel", font=("Arial", 18))
        month_label.pack(anchor=tk.W, pady=(0, 10))
        
        # Summary cards
        cards_frame = ttk.Frame(summary_frame, style="Card.TFrame")
        cards_frame.pack(fill=tk.X)
        
        # Create summary cards
        self.summary_cards = []
        card_info = [
            ("Monthly Spending", self.get_monthly_expenses(), "#FF6B6B", "💰"),
            ("Monthly Budget", self.get_total_budget(), "#4ECDC4", "📊"),
            ("Remaining Budget", self.get_remaining_budget(), "#45B7D1", "✅"),
            ("Savings Progress", self.get_savings_progress(), "#96CEB4", "🎯")
        ]
        
        for i, (title, value, color, icon) in enumerate(card_info):
            card = self.create_summary_card(cards_frame, title, value, color, icon)
            card.grid(row=0, column=i, padx=10, pady=10, sticky="nsew")
            cards_frame.grid_columnconfigure(i, weight=1)
            self.summary_cards.append(card)
        
        # Charts area
        charts_frame = ttk.Frame(dashboard_frame, style="Card.TFrame")
        charts_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        # Left chart - Spending by category
        left_chart_frame = ttk.Frame(charts_frame, style="Card.TFrame")
        left_chart_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        chart_title1 = ttk.Label(left_chart_frame, text="Spending by Category", 
                                 style="Card.TLabel", font=("Arial", 14, "bold"))
        chart_title1.pack(anchor=tk.W, pady=(0, 10))
        
        self.category_chart_canvas = self.create_category_chart(left_chart_frame)
        self.category_chart_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Right chart - Monthly trend
        right_chart_frame = ttk.Frame(charts_frame, style="Card.TFrame")
        right_chart_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        chart_title2 = ttk.Label(right_chart_frame, text="Monthly Spending Trend", 
                                 style="Card.TLabel", font=("Arial", 14, "bold"))
        chart_title2.pack(anchor=tk.W, pady=(0, 10))
        
        self.trend_chart_canvas = self.create_trend_chart(right_chart_frame)
        self.trend_chart_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def create_expense_tab(self):
        """Create the expense logging tab"""
        expense_frame = ttk.Frame(self.notebook, style="Card.TFrame")
        self.notebook.add(expense_frame, text="💸 Log Expense")
        
        # Form frame
        form_frame = ttk.Frame(expense_frame, style="Card.TFrame")
        form_frame.pack(fill=tk.X, padx=20, pady=20)
        
        title_label = ttk.Label(form_frame, text="Log New Expense", 
                                style="Title.TLabel", font=("Arial", 18))
        title_label.pack(anchor=tk.W, pady=(0, 20))
        
        # Form fields
        fields_frame = ttk.Frame(form_frame, style="Card.TFrame")
        fields_frame.pack(fill=tk.X)
        
        # Date field
        date_frame = ttk.Frame(fields_frame, style="Card.TFrame")
        date_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(date_frame, text="Date:", style="Card.TLabel", width=15).pack(side=tk.LEFT)
        self.expense_date = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        date_entry = ttk.Entry(date_frame, textvariable=self.expense_date, width=30)
        date_entry.pack(side=tk.LEFT, padx=5)
        
        # Category field
        category_frame = ttk.Frame(fields_frame, style="Card.TFrame")
        category_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(category_frame, text="Category:", style="Card.TLabel", width=15).pack(side=tk.LEFT)
        self.expense_category = tk.StringVar()
        category_combo = ttk.Combobox(category_frame, textvariable=self.expense_category, 
                                      values=self.categories, width=28, state="readonly")
        category_combo.pack(side=tk.LEFT, padx=5)
        category_combo.current(0)
        
        # Amount field
        amount_frame = ttk.Frame(fields_frame, style="Card.TFrame")
        amount_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(amount_frame, text="Amount ($):", style="Card.TLabel", width=15).pack(side=tk.LEFT)
        self.expense_amount = tk.StringVar()
        amount_entry = ttk.Entry(amount_frame, textvariable=self.expense_amount, width=30)
        amount_entry.pack(side=tk.LEFT, padx=5)
        
        # Payment method field
        payment_frame = ttk.Frame(fields_frame, style="Card.TFrame")
        payment_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(payment_frame, text="Payment Method:", style="Card.TLabel", width=15).pack(side=tk.LEFT)
        self.expense_payment = tk.StringVar()
        payment_combo = ttk.Combobox(payment_frame, textvariable=self.expense_payment, 
                                     values=self.payment_methods, width=28, state="readonly")
        payment_combo.pack(side=tk.LEFT, padx=5)
        payment_combo.current(0)
        
        # Description field
        desc_frame = ttk.Frame(fields_frame, style="Card.TFrame")
        desc_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(desc_frame, text="Description:", style="Card.TLabel", width=15).pack(side=tk.LEFT)
        self.expense_desc = tk.StringVar()
        desc_entry = ttk.Entry(desc_frame, textvariable=self.expense_desc, width=30)
        desc_entry.pack(side=tk.LEFT, padx=5)
        
        # Buttons
        button_frame = ttk.Frame(form_frame, style="Card.TFrame")
        button_frame.pack(fill=tk.X, pady=20)
        
        ttk.Button(button_frame, text="Add Expense", command=self.add_expense, 
                   style="Primary.TButton").pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Clear", command=self.clear_expense_form, 
                   style="Accent.TButton").pack(side=tk.LEFT, padx=5)
        
        # Recent expenses table
        table_frame = ttk.Frame(expense_frame, style="Card.TFrame")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        table_title = ttk.Label(table_frame, text="Recent Expenses", 
                                style="Card.TLabel", font=("Arial", 14, "bold"))
        table_title.pack(anchor=tk.W, pady=(0, 10))
        
        # Create treeview for expenses
        columns = ("ID", "Date", "Category", "Amount", "Description", "Payment")
        self.expense_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=10)
        
        # Define headings
        for col in columns:
            self.expense_tree.heading(col, text=col)
            self.expense_tree.column(col, width=100)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.expense_tree.yview)
        self.expense_tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack treeview and scrollbar
        self.expense_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Delete button
        delete_button = ttk.Button(table_frame, text="Delete Selected", 
                                   command=self.delete_expense, style="Accent.TButton")
        delete_button.pack(side=tk.BOTTOM, pady=10)
    
    def create_budget_tab(self):
        """Create the budget management tab"""
        budget_frame = ttk.Frame(self.notebook, style="Card.TFrame")
        self.notebook.add(budget_frame, text="📈 Budgets")
        
        # Top frame for budget setting
        top_frame = ttk.Frame(budget_frame, style="Card.TFrame")
        top_frame.pack(fill=tk.X, padx=20, pady=20)
        
        title_label = ttk.Label(top_frame, text="Set Monthly Budgets", 
                                style="Title.TLabel", font=("Arial", 18))
        title_label.pack(anchor=tk.W, pady=(0, 20))
        
        # Budget form
        form_frame = ttk.Frame(top_frame, style="Card.TFrame")
        form_frame.pack(fill=tk.X)
        
        # Category selection
        category_frame = ttk.Frame(form_frame, style="Card.TFrame")
        category_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(category_frame, text="Category:", style="Card.TLabel", width=15).pack(side=tk.LEFT)
        self.budget_category = tk.StringVar()
        category_combo = ttk.Combobox(category_frame, textvariable=self.budget_category, 
                                      values=self.categories, width=28, state="readonly")
        category_combo.pack(side=tk.LEFT, padx=5)
        category_combo.current(0)
        
        # Budget amount
        amount_frame = ttk.Frame(form_frame, style="Card.TFrame")
        amount_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(amount_frame, text="Monthly Limit ($):", style="Card.TLabel", width=15).pack(side=tk.LEFT)
        self.budget_amount = tk.StringVar()
        amount_entry = ttk.Entry(amount_frame, textvariable=self.budget_amount, width=30)
        amount_entry.pack(side=tk.LEFT, padx=5)
        
        # Buttons
        button_frame = ttk.Frame(form_frame, style="Card.TFrame")
        button_frame.pack(fill=tk.X, pady=20)
        
        ttk.Button(button_frame, text="Set Budget", command=self.set_budget, 
                   style="Primary.TButton").pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Clear", command=self.clear_budget_form, 
                   style="Accent.TButton").pack(side=tk.LEFT, padx=5)
        
        # Budget overview table
        table_frame = ttk.Frame(budget_frame, style="Card.TFrame")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        table_title = ttk.Label(table_frame, text="Budget Overview", 
                                style="Card.TLabel", font=("Arial", 14, "bold"))
        table_title.pack(anchor=tk.W, pady=(0, 10))
        
        # Create treeview for budgets
        columns = ("Category", "Monthly Limit", "Spent", "Remaining", "Status")
        self.budget_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)
        
        # Define headings
        for col in columns:
            self.budget_tree.heading(col, text=col)
            width = 120 if col == "Category" else 100
            self.budget_tree.column(col, width=width)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.budget_tree.yview)
        self.budget_tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack treeview and scrollbar
        self.budget_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def create_insights_tab(self):
        """Create the insights and analytics tab"""
        insights_frame = ttk.Frame(self.notebook, style="Card.TFrame")
        self.notebook.add(insights_frame, text="📊 Insights")
        
        # Top controls
        controls_frame = ttk.Frame(insights_frame, style="Card.TFrame")
        controls_frame.pack(fill=tk.X, padx=20, pady=20)
        
        title_label = ttk.Label(controls_frame, text="Spending Insights & Predictions", 
                                style="Title.TLabel", font=("Arial", 18))
        title_label.pack(anchor=tk.W, pady=(0, 20))
        
        # Time period selector
        period_frame = ttk.Frame(controls_frame, style="Card.TFrame")
        period_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(period_frame, text="Time Period:", style="Card.TLabel").pack(side=tk.LEFT, padx=(0, 10))
        
        self.insight_period = tk.StringVar(value="month")
        periods = [("This Month", "month"), ("Last 3 Months", "3months"), ("This Year", "year")]
        
        for text, value in periods:
            rb = ttk.Radiobutton(period_frame, text=text, value=value, 
                                 variable=self.insight_period, command=self.update_insights)
            rb.pack(side=tk.LEFT, padx=5)
        
        # Insights display area
        insights_display_frame = ttk.Frame(insights_frame, style="Card.TFrame")
        insights_display_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        # Left panel - Statistics
        stats_frame = ttk.Frame(insights_display_frame, style="Card.TFrame")
        stats_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        stats_title = ttk.Label(stats_frame, text="Key Statistics", 
                                style="Card.TLabel", font=("Arial", 14, "bold"))
        stats_title.pack(anchor=tk.W, pady=(0, 10))
        
        # Statistics text widget
        self.stats_text = tk.Text(stats_frame, height=12, width=40, font=("Arial", 10),
                                  bg=self.colors["card_bg"], fg=self.colors["text"])
        self.stats_text.pack(fill=tk.BOTH, expand=True)
        
        # Right panel - Predictions
        predictions_frame = ttk.Frame(insights_display_frame, style="Card.TFrame")
        predictions_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        predictions_title = ttk.Label(predictions_frame, text="Spending Predictions", 
                                      style="Card.TLabel", font=("Arial", 14, "bold"))
        predictions_title.pack(anchor=tk.W, pady=(0, 10))
        
        # Predictions text widget
        self.predictions_text = tk.Text(predictions_frame, height=12, width=40, font=("Arial", 10),
                                        bg=self.colors["card_bg"], fg=self.colors["text"])
        self.predictions_text.pack(fill=tk.BOTH, expand=True)
        
        # Bottom panel - Category breakdown chart
        chart_frame = ttk.Frame(insights_frame, style="Card.TFrame")
        chart_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        chart_title = ttk.Label(chart_frame, text="Category Breakdown", 
                                style="Card.TLabel", font=("Arial", 14, "bold"))
        chart_title.pack(anchor=tk.W, pady=(0, 10))
        
        self.insights_chart_canvas = self.create_insights_chart(chart_frame)
        self.insights_chart_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def create_bills_tab(self):
        """Create the bill reminders tab"""
        bills_frame = ttk.Frame(self.notebook, style="Card.TFrame")
        self.notebook.add(bills_frame, text="📅 Bill Reminders")
        
        # Top frame for bill entry
        top_frame = ttk.Frame(bills_frame, style="Card.TFrame")
        top_frame.pack(fill=tk.X, padx=20, pady=20)
        
        title_label = ttk.Label(top_frame, text="Manage Bill Reminders", 
                                style="Title.TLabel", font=("Arial", 18))
        title_label.pack(anchor=tk.W, pady=(0, 20))
        
        # Bill form
        form_frame = ttk.Frame(top_frame, style="Card.TFrame")
        form_frame.pack(fill=tk.X)
        
        # Bill name
        name_frame = ttk.Frame(form_frame, style="Card.TFrame")
        name_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(name_frame, text="Bill Name:", style="Card.TLabel", width=15).pack(side=tk.LEFT)
        self.bill_name = tk.StringVar()
        name_entry = ttk.Entry(name_frame, textvariable=self.bill_name, width=30)
        name_entry.pack(side=tk.LEFT, padx=5)
        
        # Bill amount
        amount_frame = ttk.Frame(form_frame, style="Card.TFrame")
        amount_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(amount_frame, text="Amount ($):", style="Card.TLabel", width=15).pack(side=tk.LEFT)
        self.bill_amount = tk.StringVar()
        amount_entry = ttk.Entry(amount_frame, textvariable=self.bill_amount, width=30)
        amount_entry.pack(side=tk.LEFT, padx=5)
        
        # Due day
        due_frame = ttk.Frame(form_frame, style="Card.TFrame")
        due_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(due_frame, text="Due Day (1-31):", style="Card.TLabel", width=15).pack(side=tk.LEFT)
        self.bill_due_day = tk.StringVar()
        due_entry = ttk.Entry(due_frame, textvariable=self.bill_due_day, width=30)
        due_entry.pack(side=tk.LEFT, padx=5)
        
        # Category
        category_frame = ttk.Frame(form_frame, style="Card.TFrame")
        category_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(category_frame, text="Category:", style="Card.TLabel", width=15).pack(side=tk.LEFT)
        self.bill_category = tk.StringVar()
        category_combo = ttk.Combobox(category_frame, textvariable=self.bill_category, 
                                      values=self.categories, width=28, state="readonly")
        category_combo.pack(side=tk.LEFT, padx=5)
        category_combo.current(0)
        
        # Buttons
        button_frame = ttk.Frame(form_frame, style="Card.TFrame")
        button_frame.pack(fill=tk.X, pady=20)
        
        ttk.Button(button_frame, text="Add Bill", command=self.add_bill, 
                   style="Primary.TButton").pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Clear", command=self.clear_bill_form, 
                   style="Accent.TButton").pack(side=tk.LEFT, padx=5)
        
        # Bills table
        table_frame = ttk.Frame(bills_frame, style="Card.TFrame")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        table_title = ttk.Label(table_frame, text="Upcoming Bills", 
                                style="Card.TLabel", font=("Arial", 14, "bold"))
        table_title.pack(anchor=tk.W, pady=(0, 10))
        
        # Create treeview for bills
        columns = ("ID", "Name", "Amount", "Due Day", "Category", "Status")
        self.bills_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=10)
        
        # Define headings
        for col in columns:
            self.bills_tree.heading(col, text=col)
            self.bills_tree.column(col, width=100)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.bills_tree.yview)
        self.bills_tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack treeview and scrollbar
        self.bills_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bill action buttons
        action_frame = ttk.Frame(table_frame, style="Card.TFrame")
        action_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=10)
        
        ttk.Button(action_frame, text="Mark as Paid", command=self.mark_bill_paid, 
                   style="Primary.TButton").pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="Delete Bill", command=self.delete_bill, 
                   style="Accent.TButton").pack(side=tk.LEFT, padx=5)
    
    def create_savings_tab(self):
        """Create the savings goals tab"""
        savings_frame = ttk.Frame(self.notebook, style="Card.TFrame")
        self.notebook.add(savings_frame, text="🎯 Savings Goals")
        
        # Top frame for goal entry
        top_frame = ttk.Frame(savings_frame, style="Card.TFrame")
        top_frame.pack(fill=tk.X, padx=20, pady=20)
        
        title_label = ttk.Label(top_frame, text="Manage Savings Goals", 
                                style="Title.TLabel", font=("Arial", 18))
        title_label.pack(anchor=tk.W, pady=(0, 20))
        
        # Goal form
        form_frame = ttk.Frame(top_frame, style="Card.TFrame")
        form_frame.pack(fill=tk.X)
        
        # Goal name
        name_frame = ttk.Frame(form_frame, style="Card.TFrame")
        name_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(name_frame, text="Goal Name:", style="Card.TLabel", width=15).pack(side=tk.LEFT)
        self.goal_name = tk.StringVar()
        name_entry = ttk.Entry(name_frame, textvariable=self.goal_name, width=30)
        name_entry.pack(side=tk.LEFT, padx=5)
        
        # Target amount
        target_frame = ttk.Frame(form_frame, style="Card.TFrame")
        target_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(target_frame, text="Target Amount ($):", style="Card.TLabel", width=15).pack(side=tk.LEFT)
        self.goal_target = tk.StringVar()
        target_entry = ttk.Entry(target_frame, textvariable=self.goal_target, width=30)
        target_entry.pack(side=tk.LEFT, padx=5)
        
        # Current amount
        current_frame = ttk.Frame(form_frame, style="Card.TFrame")
        current_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(current_frame, text="Current Amount ($):", style="Card.TLabel", width=15).pack(side=tk.LEFT)
        self.goal_current = tk.StringVar(value="0")
        current_entry = ttk.Entry(current_frame, textvariable=self.goal_current, width=30)
        current_entry.pack(side=tk.LEFT, padx=5)
        
        # Target date
        date_frame = ttk.Frame(form_frame, style="Card.TFrame")
        date_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(date_frame, text="Target Date (YYYY-MM-DD):", style="Card.TLabel", width=20).pack(side=tk.LEFT)
        self.goal_date = tk.StringVar()
        date_entry = ttk.Entry(date_frame, textvariable=self.goal_date, width=25)
        date_entry.pack(side=tk.LEFT, padx=5)
        
        # Buttons
        button_frame = ttk.Frame(form_frame, style="Card.TFrame")
        button_frame.pack(fill=tk.X, pady=20)
        
        ttk.Button(button_frame, text="Add Goal", command=self.add_savings_goal, 
                   style="Primary.TButton").pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Clear", command=self.clear_goal_form, 
                   style="Accent.TButton").pack(side=tk.LEFT, padx=5)
        
        # Goals table
        table_frame = ttk.Frame(savings_frame, style="Card.TFrame")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        table_title = ttk.Label(table_frame, text="Your Savings Goals", 
                                style="Card.TLabel", font=("Arial", 14, "bold"))
        table_title.pack(anchor=tk.W, pady=(0, 10))
        
        # Create treeview for goals
        columns = ("ID", "Name", "Target", "Current", "Progress", "Due Date")
        self.goals_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=10)
        
        # Define headings
        for col in columns:
            self.goals_tree.heading(col, text=col)
            width = 120 if col == "Name" else 100
            self.goals_tree.column(col, width=width)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.goals_tree.yview)
        self.goals_tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack treeview and scrollbar
        self.goals_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Goal action buttons
        action_frame = ttk.Frame(table_frame, style="Card.TFrame")
        action_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=10)
        
        ttk.Button(action_frame, text="Update Progress", command=self.update_goal_progress, 
                   style="Primary.TButton").pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="Delete Goal", command=self.delete_savings_goal, 
                   style="Accent.TButton").pack(side=tk.LEFT, padx=5)
    
    def create_receipt_parser_tab(self):
        """Create the receipt parser tab"""
        parser_frame = ttk.Frame(self.notebook, style="Card.TFrame")
        self.notebook.add(parser_frame, text="🧾 Receipt Parser")
        
        # Top frame
        top_frame = ttk.Frame(parser_frame, style="Card.TFrame")
        top_frame.pack(fill=tk.X, padx=20, pady=20)
        
        title_label = ttk.Label(top_frame, text="Receipt Parser (Text Files)", 
                                style="Title.TLabel", font=("Arial", 18))
        title_label.pack(anchor=tk.W, pady=(0, 20))
        
        # Instructions
        instructions = "Upload a text file containing receipt data. The parser will extract amounts and categories."
        instr_label = ttk.Label(top_frame, text=instructions, style="Card.TLabel", wraplength=600)
        instr_label.pack(anchor=tk.W, pady=(0, 20))
        
        # File selection frame
        file_frame = ttk.Frame(top_frame, style="Card.TFrame")
        file_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(file_frame, text="Select file:", style="Card.TLabel", width=10).pack(side=tk.LEFT)
        self.file_path = tk.StringVar()
        file_entry = ttk.Entry(file_frame, textvariable=self.file_path, width=50)
        file_entry.pack(side=tk.LEFT, padx=5)
        
        browse_button = ttk.Button(file_frame, text="Browse", command=self.browse_file, 
                                   style="Primary.TButton")
        browse_button.pack(side=tk.LEFT, padx=5)
        
        # Parse button
        parse_button = ttk.Button(top_frame, text="Parse Receipt", command=self.parse_receipt, 
                                  style="Accent.TButton", width=20)
        parse_button.pack(pady=10)
        
        # Parsed results frame
        results_frame = ttk.Frame(parser_frame, style="Card.TFrame")
        results_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        results_title = ttk.Label(results_frame, text="Parsed Results", 
                                  style="Card.TLabel", font=("Arial", 14, "bold"))
        results_title.pack(anchor=tk.W, pady=(0, 10))
        
        # Results text widget
        self.results_text = tk.Text(results_frame, height=15, font=("Arial", 10),
                                    bg=self.colors["card_bg"], fg=self.colors["text"])
        self.results_text.pack(fill=tk.BOTH, expand=True)
        
        # Add to expenses button
        add_button = ttk.Button(results_frame, text="Add to Expenses", 
                                command=self.add_parsed_expenses, style="Primary.TButton")
        add_button.pack(side=tk.BOTTOM, pady=10)
    
    def create_export_tab(self):
        """Create the export data tab"""
        export_frame = ttk.Frame(self.notebook, style="Card.TFrame")
        self.notebook.add(export_frame, text="📁 Export Data")
        
        # Top frame
        top_frame = ttk.Frame(export_frame, style="Card.TFrame")
        top_frame.pack(fill=tk.X, padx=20, pady=20)
        
        title_label = ttk.Label(top_frame, text="Export Financial Data", 
                                style="Title.TLabel", font=("Arial", 18))
        title_label.pack(anchor=tk.W, pady=(0, 20))
        
        # Export options
        options_frame = ttk.Frame(top_frame, style="Card.TFrame")
        options_frame.pack(fill=tk.X, pady=10)
        
        self.export_format = tk.StringVar(value="csv")
        
        ttk.Label(options_frame, text="Export Format:", style="Card.TLabel", width=15).pack(side=tk.LEFT)
        
        formats = [("CSV", "csv"), ("JSON", "json"), ("Excel", "excel")]
        for text, value in formats:
            rb = ttk.Radiobutton(options_frame, text=text, value=value, 
                                 variable=self.export_format)
            rb.pack(side=tk.LEFT, padx=10)
        
        # Date range
        range_frame = ttk.Frame(top_frame, style="Card.TFrame")
        range_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(range_frame, text="Date Range:", style="Card.TLabel", width=15).pack(side=tk.LEFT)
        
        self.export_start_date = tk.StringVar(value=(datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d"))
        ttk.Label(range_frame, text="From:", style="Card.TLabel").pack(side=tk.LEFT, padx=(10, 0))
        start_entry = ttk.Entry(range_frame, textvariable=self.export_start_date, width=12)
        start_entry.pack(side=tk.LEFT, padx=5)
        
        self.export_end_date = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        ttk.Label(range_frame, text="To:", style="Card.TLabel").pack(side=tk.LEFT, padx=(10, 0))
        end_entry = ttk.Entry(range_frame, textvariable=self.export_end_date, width=12)
        end_entry.pack(side=tk.LEFT, padx=5)
        
        # Data types to export
        data_frame = ttk.Frame(top_frame, style="Card.TFrame")
        data_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(data_frame, text="Data to Export:", style="Card.TLabel", width=15).pack(side=tk.LEFT)
        
        self.export_expenses = tk.BooleanVar(value=True)
        self.export_budgets = tk.BooleanVar(value=True)
        self.export_bills = tk.BooleanVar(value=True)
        self.export_savings = tk.BooleanVar(value=True)
        
        ttk.Checkbutton(data_frame, text="Expenses", variable=self.export_expenses, 
                        style="Card.TLabel").pack(side=tk.LEFT, padx=10)
        ttk.Checkbutton(data_frame, text="Budgets", variable=self.export_budgets, 
                        style="Card.TLabel").pack(side=tk.LEFT, padx=10)
        ttk.Checkbutton(data_frame, text="Bills", variable=self.export_bills, 
                        style="Card.TLabel").pack(side=tk.LEFT, padx=10)
        ttk.Checkbutton(data_frame, text="Savings Goals", variable=self.export_savings, 
                        style="Card.TLabel").pack(side=tk.LEFT, padx=10)
        
        # Export button
        export_button = ttk.Button(top_frame, text="Export Data", command=self.export_data, 
                                   style="Accent.TButton", width=20)
        export_button.pack(pady=20)
        
        # Export history
        history_frame = ttk.Frame(export_frame, style="Card.TFrame")
        history_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        history_title = ttk.Label(history_frame, text="Recent Exports", 
                                  style="Card.TLabel", font=("Arial", 14, "bold"))
        history_title.pack(anchor=tk.W, pady=(0, 10))
        
        # History listbox
        self.export_history_listbox = tk.Listbox(history_frame, height=10, font=("Arial", 10),
                                                 bg=self.colors["card_bg"], fg=self.colors["text"])
        self.export_history_listbox.pack(fill=tk.BOTH, expand=True)
        
        # Load export history
        self.load_export_history()
    
    # ============================================
    # HELPER METHODS
    # ============================================
    
    def create_summary_card(self, parent, title, value, color, icon):
        """Create a summary card widget"""
        card = ttk.Frame(parent, style="Card.TFrame", relief=tk.RAISED, borderwidth=1)
        
        # Icon and title
        title_frame = ttk.Frame(card, style="Card.TFrame")
        title_frame.pack(fill=tk.X, padx=10, pady=(10, 5))
        
        icon_label = ttk.Label(title_frame, text=icon, style="Card.TLabel", font=("Arial", 14))
        icon_label.pack(side=tk.LEFT)
        
        title_label = ttk.Label(title_frame, text=title, style="Card.TLabel", font=("Arial", 11, "bold"))
        title_label.pack(side=tk.LEFT, padx=5)
        
        # Value with colored background
        value_frame = ttk.Frame(card, style="Card.TFrame")
        value_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        # Create a canvas for colored value background
        canvas = tk.Canvas(value_frame, height=40, highlightthickness=0, bg=self.colors["card_bg"])
        canvas.pack(fill=tk.X)
        
        # Draw rounded rectangle
        canvas.create_rectangle(0, 0, 200, 40, fill=color, outline=color)
        
        # Value text
        if isinstance(value, (int, float)):
            value_text = f"${value:,.2f}"
        else:
            value_text = str(value)
        canvas.create_text(100, 20, text=value_text, font=("Arial", 16, "bold"), fill="white")
        
        return card
    
    def create_category_chart(self, parent):
        """Create a pie chart for spending by category"""
        # Get data
        data = self.get_spending_by_category()
        
        # Create figure
        fig = Figure(figsize=(5, 4), dpi=80, facecolor=self.colors["card_bg"])
        ax = fig.add_subplot(111)
        
        if data:
            categories = [item[0] for item in data]
            amounts = [item[1] for item in data]
            
            # Create pie chart
            colors = plt.cm.Set3(np.linspace(0, 1, len(categories)))
            wedges, texts, autotexts = ax.pie(amounts, labels=categories, autopct='%1.1f%%',
                                              colors=colors, startangle=90)
            
            # Style the text
            for text in texts:
                text.set_fontsize(9)
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontsize(9)
                autotext.set_fontweight('bold')
            
            ax.set_title('Spending by Category', fontsize=12, fontweight='bold', 
                         color=self.colors["text"], pad=20)
        else:
            ax.text(0.5, 0.5, 'No data available', horizontalalignment='center',
                    verticalalignment='center', transform=ax.transAxes,
                    fontsize=12, color=self.colors["text"])
            ax.set_axis_off()
        
        fig.tight_layout()
        
        # Create canvas
        canvas = FigureCanvasTkAgg(fig, parent)
        return canvas
    
    def create_trend_chart(self, parent):
        """Create a line chart for monthly spending trend"""
        # Get data
        data = self.get_monthly_trend()
        
        # Create figure
        fig = Figure(figsize=(5, 4), dpi=80, facecolor=self.colors["card_bg"])
        ax = fig.add_subplot(111)
        
        if data:
            months = [item[0] for item in data]
            amounts = [item[1] for item in data]
            
            # Create line chart
            ax.plot(months, amounts, marker='o', color=self.colors["primary"], linewidth=2)
            ax.fill_between(months, amounts, alpha=0.3, color=self.colors["primary"])
            
            # Style the chart
            ax.set_xlabel('Month', fontsize=10, color=self.colors["text"])
            ax.set_ylabel('Amount ($)', fontsize=10, color=self.colors["text"])
            ax.set_title('Monthly Spending Trend', fontsize=12, fontweight='bold', 
                         color=self.colors["text"], pad=20)
            ax.tick_params(colors=self.colors["text"])
            ax.grid(True, alpha=0.3)
            
            # Rotate x-axis labels for better readability
            plt.setp(ax.get_xticklabels(), rotation=45, ha='right')
        else:
            ax.text(0.5, 0.5, 'No data available', horizontalalignment='center',
                    verticalalignment='center', transform=ax.transAxes,
                    fontsize=12, color=self.colors["text"])
            ax.set_axis_off()
        
        fig.tight_layout()
        
        # Create canvas
        canvas = FigureCanvasTkAgg(fig, parent)
        return canvas
    
    def create_insights_chart(self, parent):
        """Create a bar chart for insights"""
        # Get data
        data = self.get_spending_by_category()
        
        # Create figure
        fig = Figure(figsize=(8, 4), dpi=80, facecolor=self.colors["card_bg"])
        ax = fig.add_subplot(111)
        
        if data:
            categories = [item[0] for item in data]
            amounts = [item[1] for item in data]
            
            # Create bar chart
            bars = ax.bar(categories, amounts, color=self.colors["primary"], alpha=0.7)
            
            # Add value labels on top of bars
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                        f'${height:.0f}', ha='center', va='bottom', fontsize=9)
            
            # Style the chart
            ax.set_xlabel('Category', fontsize=10, color=self.colors["text"])
            ax.set_ylabel('Amount ($)', fontsize=10, color=self.colors["text"])
            ax.set_title('Spending by Category (Current Period)', fontsize=12, fontweight='bold', 
                         color=self.colors["text"], pad=20)
            ax.tick_params(colors=self.colors["text"])
            ax.grid(True, alpha=0.3, axis='y')
            
            # Rotate x-axis labels for better readability
            plt.setp(ax.get_xticklabels(), rotation=45, ha='right')
        else:
            ax.text(0.5, 0.5, 'No data available', horizontalalignment='center',
                    verticalalignment='center', transform=ax.transAxes,
                    fontsize=12, color=self.colors["text"])
            ax.set_axis_off()
        
        fig.tight_layout()
        
        # Create canvas
        canvas = FigureCanvasTkAgg(fig, parent)
        return canvas
    
    # ============================================
    # DATA METHODS
    # ============================================
    
    def load_data(self):
        """Load data into all views"""
        self.load_recent_expenses()
        self.load_budgets()
        self.load_bills()
        self.load_savings_goals()
        self.update_insights()
        
        # Update dashboard charts
        self.update_dashboard_charts()
    
    def load_recent_expenses(self):
        """Load recent expenses into the treeview"""
        # Clear existing items
        for item in self.expense_tree.get_children():
            self.expense_tree.delete(item)
        
        # Query database
        query = "SELECT id, date, category, amount, description, payment_method FROM expenses ORDER BY date DESC LIMIT 50"
        expenses = self.db.execute_query(query)
        
        # Add to treeview
        for expense in expenses:
            # Format amount with 2 decimal places
            formatted_amount = f"${expense[3]:,.2f}"
            self.expense_tree.insert("", tk.END, values=(expense[0], expense[1], expense[2], 
                                                         formatted_amount, expense[4], expense[5]))
    
    def load_budgets(self):
        """Load budgets into the treeview"""
        # Clear existing items
        for item in self.budget_tree.get_children():
            self.budget_tree.delete(item)
        
        # Get current month and year
        current_month = datetime.now().month
        current_year = datetime.now().year
        
        # Query database for budgets
        budgets = self.db.execute_query("SELECT category, monthly_limit FROM budgets")
        
        for budget in budgets:
            category = budget[0]
            limit = budget[1]
            
            # Get spent amount for this category in current month
            query = """
                SELECT COALESCE(SUM(amount), 0) 
                FROM expenses 
                WHERE category = ? 
                AND strftime('%Y', date) = ? 
                AND strftime('%m', date) = ?
            """
            spent = self.db.execute_query(query, (category, str(current_year), f"{current_month:02d}"))
            spent_amount = spent[0][0] if spent else 0
            
            # Calculate remaining
            remaining = limit - spent_amount
            
            # Determine status
            if spent_amount == 0:
                status = "No spending"
                status_color = "blue"
            elif spent_amount <= limit * 0.7:
                status = "On track"
                status_color = "green"
            elif spent_amount <= limit * 0.9:
                status = "Warning"
                status_color = "orange"
            else:
                status = "Over budget"
                status_color = "red"
            
            # Format values
            limit_str = f"${limit:,.2f}"
            spent_str = f"${spent_amount:,.2f}"
            remaining_str = f"${remaining:,.2f}"
            
            # Insert into treeview
            self.budget_tree.insert("", tk.END, values=(category, limit_str, spent_str, 
                                                        remaining_str, status), tags=(status_color,))
        
        # Configure tag colors
        self.budget_tree.tag_configure("green", foreground="green")
        self.budget_tree.tag_configure("orange", foreground="orange")
        self.budget_tree.tag_configure("red", foreground="red")
        self.budget_tree.tag_configure("blue", foreground="blue")
    
    def load_bills(self):
        """Load bills into the treeview"""
        # Clear existing items
        for item in self.bills_tree.get_children():
            self.bills_tree.delete(item)
        
        # Query database
        query = "SELECT id, name, amount, due_day, category, is_active FROM bills ORDER BY due_day"
        bills = self.db.execute_query(query)
        
        # Get current day
        current_day = datetime.now().day
        
        for bill in bills:
            bill_id, name, amount, due_day, category, is_active = bill
            
            # Determine status
            if is_active == 0:
                status = "Paid"
                status_color = "green"
            elif due_day < current_day:
                status = "Overdue"
                status_color = "red"
            elif due_day - current_day <= 3:
                status = "Due soon"
                status_color = "orange"
            else:
                status = "Upcoming"
                status_color = "blue"
            
            # Format amount
            amount_str = f"${amount:,.2f}"
            
            # Insert into treeview
            self.bills_tree.insert("", tk.END, values=(bill_id, name, amount_str, 
                                                       due_day, category, status), tags=(status_color,))
        
        # Configure tag colors
        self.bills_tree.tag_configure("green", foreground="green")
        self.bills_tree.tag_configure("orange", foreground="orange")
        self.bills_tree.tag_configure("red", foreground="red")
        self.bills_tree.tag_configure("blue", foreground="blue")
    
    def load_savings_goals(self):
        """Load savings goals into the treeview"""
        # Clear existing items
        for item in self.goals_tree.get_children():
            self.goals_tree.delete(item)
        
        # Query database
        query = "SELECT id, name, target_amount, current_amount, target_date FROM savings_goals"
        goals = self.db.execute_query(query)
        
        for goal in goals:
            goal_id, name, target, current, target_date = goal
            
            # Calculate progress
            if target > 0:
                progress = (current / target * 100)
            else:
                progress = 0
            
            # Format values
            target_str = f"${target:,.2f}"
            current_str = f"${current:,.2f}"
            progress_str = f"{progress:.1f}%"
            
            # Format date
            if target_date:
                try:
                    date_obj = datetime.strptime(target_date, "%Y-%m-%d")
                    date_str = date_obj.strftime("%b %d, %Y")
                except ValueError:
                    date_str = "Invalid date"
            else:
                date_str = "No date"
            
            # Determine progress color
            if progress >= 100:
                progress_color = "green"
            elif progress >= 75:
                progress_color = "orange"
            else:
                progress_color = "blue"
            
            # Insert into treeview
            self.goals_tree.insert("", tk.END, values=(goal_id, name, target_str, 
                                                       current_str, progress_str, date_str), 
                                   tags=(progress_color,))
        
        # Configure tag colors
        self.goals_tree.tag_configure("green", foreground="green")
        self.goals_tree.tag_configure("orange", foreground="orange")
        self.goals_tree.tag_configure("blue", foreground="blue")
    
    def load_export_history(self):
        """Load export history into the listbox"""
        # Clear existing items
        self.export_history_listbox.delete(0, tk.END)
        
        # Check if export history file exists
        if os.path.exists("export_history.txt"):
            with open("export_history.txt", "r") as f:
                lines = f.readlines()
                for line in lines[-10:]:  # Show last 10 exports
                    self.export_history_listbox.insert(tk.END, line.strip())
    
    def update_dashboard_charts(self):
        """Update the charts on the dashboard"""
        # Update category chart
        fig = self.category_chart_canvas.figure
        fig.clear()
        ax = fig.add_subplot(111)
        
        # Get data
        data = self.get_spending_by_category()
        
        if data:
            categories = [item[0] for item in data]
            amounts = [item[1] for item in data]
            
            # Create pie chart
            colors = plt.cm.Set3(np.linspace(0, 1, len(categories)))
            wedges, texts, autotexts = ax.pie(amounts, labels=categories, autopct='%1.1f%%',
                                              colors=colors, startangle=90)
            
            # Style the text
            for text in texts:
                text.set_fontsize(9)
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontsize(9)
                autotext.set_fontweight('bold')
            
            ax.set_title('Spending by Category', fontsize=12, fontweight='bold', 
                         color=self.colors["text"], pad=20)
        else:
            ax.text(0.5, 0.5, 'No data available', horizontalalignment='center',
                    verticalalignment='center', transform=ax.transAxes,
                    fontsize=12, color=self.colors["text"])
            ax.set_axis_off()
        
        fig.tight_layout()
        self.category_chart_canvas.draw()
        
        # Update trend chart
        fig = self.trend_chart_canvas.figure
        fig.clear()
        ax = fig.add_subplot(111)
        
        # Get data
        data = self.get_monthly_trend()
        
        if data:
            months = [item[0] for item in data]
            amounts = [item[1] for item in data]
            
            # Create line chart
            ax.plot(months, amounts, marker='o', color=self.colors["primary"], linewidth=2)
            ax.fill_between(months, amounts, alpha=0.3, color=self.colors["primary"])
            
            # Style the chart
            ax.set_xlabel('Month', fontsize=10, color=self.colors["text"])
            ax.set_ylabel('Amount ($)', fontsize=10, color=self.colors["text"])
            ax.set_title('Monthly Spending Trend', fontsize=12, fontweight='bold', 
                         color=self.colors["text"], pad=20)
            ax.tick_params(colors=self.colors["text"])
            ax.grid(True, alpha=0.3)
            
            # Rotate x-axis labels for better readability
            plt.setp(ax.get_xticklabels(), rotation=45, ha='right')
        else:
            ax.text(0.5, 0.5, 'No data available', horizontalalignment='center',
                    verticalalignment='center', transform=ax.transAxes,
                    fontsize=12, color=self.colors["text"])
            ax.set_axis_off()
        
        fig.tight_layout()
        self.trend_chart_canvas.draw()
        
        # Update summary cards
        self.update_summary_cards()
    
    def update_summary_cards(self):
        """Update the summary cards on the dashboard"""
        # Update card values
        card_values = [
            self.get_monthly_expenses(),
            self.get_total_budget(),
            self.get_remaining_budget(),
            self.get_savings_progress()
        ]
        
        # Update status bar
        today_expenses = self.get_today_expenses()
        monthly_expenses = self.get_monthly_expenses()
        self.stats_label.config(text=f"Today: ${today_expenses:.2f} | This Month: ${monthly_expenses:.2f}")
    
    def update_insights(self):
        """Update the insights tab with current data"""
        # Get period
        period = self.insight_period.get()
        
        # Get statistics
        stats = self.get_statistics(period)
        
        # Update statistics text
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(1.0, stats)
        
        # Get predictions
        predictions = self.get_predictions(period)
        
        # Update predictions text
        self.predictions_text.delete(1.0, tk.END)
        self.predictions_text.insert(1.0, predictions)
        
        # Update insights chart
        fig = self.insights_chart_canvas.figure
        fig.clear()
        ax = fig.add_subplot(111)
        
        # Get data
        data = self.get_spending_by_category()
        
        if data:
            categories = [item[0] for item in data]
            amounts = [item[1] for item in data]
            
            # Create bar chart
            bars = ax.bar(categories, amounts, color=self.colors["primary"], alpha=0.7)
            
            # Add value labels on top of bars
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                        f'${height:.0f}', ha='center', va='bottom', fontsize=9)
            
            # Style the chart
            ax.set_xlabel('Category', fontsize=10, color=self.colors["text"])
            ax.set_ylabel('Amount ($)', fontsize=10, color=self.colors["text"])
            ax.set_title('Spending by Category (Current Period)', fontsize=12, fontweight='bold', 
                         color=self.colors["text"], pad=20)
            ax.tick_params(colors=self.colors["text"])
            ax.grid(True, alpha=0.3, axis='y')
            
            # Rotate x-axis labels for better readability
            plt.setp(ax.get_xticklabels(), rotation=45, ha='right')
        else:
            ax.text(0.5, 0.5, 'No data available', horizontalalignment='center',
                    verticalalignment='center', transform=ax.transAxes,
                    fontsize=12, color=self.colors["text"])
            ax.set_axis_off()
        
        fig.tight_layout()
        self.insights_chart_canvas.draw()
    
    # ============================================
    # DATA RETRIEVAL METHODS
    # ============================================
    
    def get_today_expenses(self):
        """Get total expenses for today"""
        today = datetime.now().strftime("%Y-%m-%d")
        query = "SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE date = ?"
        result = self.db.execute_query(query, (today,))
        return result[0][0] if result else 0
    
    def get_monthly_expenses(self):
        """Get total expenses for current month"""
        current_month = datetime.now().month
        current_year = datetime.now().year
        query = """
            SELECT COALESCE(SUM(amount), 0) 
            FROM expenses 
            WHERE strftime('%Y', date) = ? AND strftime('%m', date) = ?
        """
        result = self.db.execute_query(query, (str(current_year), f"{current_month:02d}"))
        return result[0][0] if result else 0
    
    def get_total_budget(self):
        """Get total budget for all categories"""
        query = "SELECT COALESCE(SUM(monthly_limit), 0) FROM budgets"
        result = self.db.execute_query(query)
        return result[0][0] if result else 0
    
    def get_remaining_budget(self):
        """Get remaining budget for current month"""
        total_budget = self.get_total_budget()
        monthly_expenses = self.get_monthly_expenses()
        return max(total_budget - monthly_expenses, 0)
    
    def get_savings_progress(self):
        """Get overall savings progress"""
        query = """
            SELECT 
                COALESCE(SUM(current_amount), 0) as current,
                COALESCE(SUM(target_amount), 0) as target
            FROM savings_goals
        """
        result = self.db.execute_query(query)
        
        if result and result[0][1] > 0:
            current, target = result[0]
            return f"{(current/target*100):.1f}%"
        return "0%"
    
    def get_spending_by_category(self):
        """Get spending by category for current month"""
        current_month = datetime.now().month
        current_year = datetime.now().year
        query = """
            SELECT category, COALESCE(SUM(amount), 0) as total
            FROM expenses
            WHERE strftime('%Y', date) = ? AND strftime('%m', date) = ?
            GROUP BY category
            ORDER BY total DESC
        """
        result = self.db.execute_query(query, (str(current_year), f"{current_month:02d}"))
        return result if result else []
    
    def get_monthly_trend(self):
        """Get monthly spending trend for the last 6 months"""
        # Get current date
        current_date = datetime.now()
        
        # Generate last 6 months
        months = []
        for i in range(5, -1, -1):
            # Calculate month offset
            month_offset = current_date.month - i
            year_offset = current_date.year
            
            if month_offset <= 0:
                month_offset += 12
                year_offset -= 1
            
            months.append((f"{year_offset}-{month_offset:02d}", year_offset, month_offset))
        
        # Query for each month
        results = []
        for month_str, year, month in months:
            query = """
                SELECT COALESCE(SUM(amount), 0)
                FROM expenses
                WHERE strftime('%Y', date) = ? AND strftime('%m', date) = ?
            """
            result = self.db.execute_query(query, (str(year), f"{month:02d}"))
            total = result[0][0] if result else 0
            
            # Format month name
            month_name = datetime(year, month, 1).strftime("%b %y")
            results.append((month_name, total))
        
        return results
    
    def get_statistics(self, period):
        """Get statistics for the specified period"""
        # Define date range based on period
        end_date = datetime.now()
        
        if period == "month":
            start_date = datetime(end_date.year, end_date.month, 1)
        elif period == "3months":
            start_date = end_date - timedelta(days=90)
        else:  # year
            start_date = datetime(end_date.year, 1, 1)
        
        start_date_str = start_date.strftime("%Y-%m-%d")
        end_date_str = end_date.strftime("%Y-%m-%d")
        
        # Query expenses for period - FIXED to handle NULL values
        query = """
            SELECT 
                COALESCE(SUM(amount), 0) as total,
                COALESCE(AVG(amount), 0) as avg,
                COUNT(*) as count,
                COALESCE(MIN(amount), 0) as min,
                COALESCE(MAX(amount), 0) as max
            FROM expenses
            WHERE date BETWEEN ? AND ?
        """
        result = self.db.execute_query(query, (start_date_str, end_date_str))
        
        if result and result[0][2] > 0:  # Check if count > 0
            total, avg, count, min_val, max_val = result[0]
            
            # Get top category
            category_query = """
                SELECT category, SUM(amount) as total
                FROM expenses
                WHERE date BETWEEN ? AND ?
                GROUP BY category
                ORDER BY total DESC
                LIMIT 1
            """
            category_result = self.db.execute_query(category_query, (start_date_str, end_date_str))
            top_category = category_result[0][0] if category_result else "N/A"
            
            # Format statistics
            stats_text = f"📊 Statistics for {period.capitalize()}:\n"
            stats_text += "=" * 40 + "\n\n"
            stats_text += f"Total Spending: ${total:,.2f}\n"
            stats_text += f"Number of Transactions: {count}\n"
            stats_text += f"Average Transaction: ${avg:,.2f}\n"
            stats_text += f"Smallest Transaction: ${min_val:,.2f}\n"
            stats_text += f"Largest Transaction: ${max_val:,.2f}\n"
            stats_text += f"Top Spending Category: {top_category}\n\n"
            
            # Add budget comparison if applicable
            if period == "month":
                remaining = self.get_remaining_budget()
                stats_text += f"Remaining Budget: ${remaining:,.2f}\n"
                
                if remaining < 0:
                    stats_text += "⚠️ You are over budget!\n"
                elif remaining < 100:
                    stats_text += "⚠️ Budget is running low\n"
                else:
                    stats_text += "✅ Budget is on track\n"
            
            return stats_text
        else:
            # No data available
            stats_text = f"📊 Statistics for {period.capitalize()}:\n"
            stats_text += "=" * 40 + "\n\n"
            stats_text += "No transactions found for this period.\n\n"
            stats_text += "Start by adding some expenses in the 'Log Expense' tab!"
            
            return stats_text
    
    def get_predictions(self, period):
        """Get spending predictions for the specified period"""
        # Get historical data
        if period == "month":
            # Predict end of month spending
            current_day = datetime.now().day
            current_month_expenses = self.get_monthly_expenses()
            
            # Get days in current month
            year = datetime.now().year
            month = datetime.now().month
            days_in_month = monthrange(year, month)[1]
            
            # Calculate average daily spending
            if current_day > 0:
                avg_daily = current_month_expenses / current_day
            else:
                avg_daily = 0
            
            # Predict end of month total
            predicted_total = avg_daily * days_in_month
            
            # Get monthly budget
            monthly_budget = self.get_total_budget()
            
            # Format predictions
            predictions_text = f"📈 Predictions for End of Month:\n"
            predictions_text += "=" * 40 + "\n\n"
            predictions_text += f"Current Spending: ${current_month_expenses:,.2f}\n"
            predictions_text += f"Average Daily: ${avg_daily:,.2f}\n"
            predictions_text += f"Predicted Month End: ${predicted_total:,.2f}\n"
            predictions_text += f"Monthly Budget: ${monthly_budget:,.2f}\n\n"
            
            # Add insights
            if predicted_total > monthly_budget * 1.2:
                predictions_text += "⚠️ Warning: You're projected to significantly exceed your budget!\n"
                predictions_text += "Consider reducing discretionary spending.\n"
            elif predicted_total > monthly_budget:
                predictions_text += "⚠️ Caution: You're projected to exceed your budget.\n"
                predictions_text += "Try to stay within your limits for the rest of the month.\n"
            elif current_month_expenses > 0:
                predictions_text += "✅ Good news: You're projected to stay within budget!\n"
                predictions_text += f"Projected savings: ${monthly_budget - predicted_total:,.2f}\n"
            else:
                predictions_text += "📝 No spending data yet. Add some expenses to see predictions.\n"
            
            return predictions_text
        
        return "Predictions are currently available only for monthly period."
    
    # ============================================
    # ACTION METHODS
    # ============================================
    
    def add_expense(self):
        """Add a new expense to the database"""
        # Get values from form
        date = self.expense_date.get()
        category = self.expense_category.get()
        amount = self.expense_amount.get()
        description = self.expense_desc.get()
        payment_method = self.expense_payment.get()
        
        # Validate inputs
        if not date or not category or not amount:
            messagebox.showerror("Error", "Please fill in all required fields (Date, Category, Amount)")
            return
        
        try:
            amount_float = float(amount)
            if amount_float <= 0:
                messagebox.showerror("Error", "Amount must be greater than 0")
                return
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid number for amount")
            return
        
        # Insert into database
        query = """
            INSERT INTO expenses (date, category, amount, description, payment_method)
            VALUES (?, ?, ?, ?, ?)
        """
        self.db.execute_query(query, (date, category, amount_float, description, payment_method))
        
        # Show success message
        messagebox.showinfo("Success", f"Expense of ${amount_float:.2f} added successfully!")
        
        # Clear form and refresh data
        self.clear_expense_form()
        self.load_recent_expenses()
        self.load_budgets()
        self.update_dashboard_charts()
        self.update_insights()
        
        # Update status
        self.status_label.config(text=f"Expense added: {category} - ${amount_float:.2f}")
    
    def clear_expense_form(self):
        """Clear the expense form"""
        self.expense_date.set(datetime.now().strftime("%Y-%m-%d"))
        self.expense_category.set(self.categories[0])
        self.expense_amount.set("")
        self.expense_desc.set("")
        self.expense_payment.set(self.payment_methods[0])
    
    def delete_expense(self):
        """Delete the selected expense"""
        # Get selected item
        selected_item = self.expense_tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select an expense to delete")
            return
        
        # Get expense ID
        item = self.expense_tree.item(selected_item[0])
        expense_id = item['values'][0]
        
        # Confirm deletion
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this expense?"):
            # Delete from database
            query = "DELETE FROM expenses WHERE id = ?"
            self.db.execute_query(query, (expense_id,))
            
            # Refresh data
            self.load_recent_expenses()
            self.load_budgets()
            self.update_dashboard_charts()
            self.update_insights()
            
            # Update status
            self.status_label.config(text=f"Expense deleted")
    
    def set_budget(self):
        """Set or update a budget for a category"""
        # Get values from form
        category = self.budget_category.get()
        amount = self.budget_amount.get()
        
        # Validate inputs
        if not category or not amount:
            messagebox.showerror("Error", "Please fill in all required fields")
            return
        
        try:
            amount_float = float(amount)
            if amount_float <= 0:
                messagebox.showerror("Error", "Budget amount must be greater than 0")
                return
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid number for budget amount")
            return
        
        # Check if budget already exists for this category
        check_query = "SELECT id FROM budgets WHERE category = ?"
        existing = self.db.execute_query(check_query, (category,))
        
        if existing:
            # Update existing budget
            update_query = "UPDATE budgets SET monthly_limit = ? WHERE category = ?"
            self.db.execute_query(update_query, (amount_float, category))
            messagebox.showinfo("Success", f"Budget for {category} updated to ${amount_float:.2f}")
        else:
            # Insert new budget
            insert_query = "INSERT INTO budgets (category, monthly_limit, created_date) VALUES (?, ?, ?)"
            created_date = datetime.now().strftime("%Y-%m-%d")
            self.db.execute_query(insert_query, (category, amount_float, created_date))
            messagebox.showinfo("Success", f"Budget for {category} set to ${amount_float:.2f}")
        
        # Clear form and refresh data
        self.clear_budget_form()
        self.load_budgets()
        self.update_dashboard_charts()
        self.update_insights()
        
        # Update status
        self.status_label.config(text=f"Budget set: {category} - ${amount_float:.2f}")
    
    def clear_budget_form(self):
        """Clear the budget form"""
        self.budget_category.set(self.categories[0])
        self.budget_amount.set("")
    
    def add_bill(self):
        """Add a new bill reminder"""
        # Get values from form
        name = self.bill_name.get()
        amount = self.bill_amount.get()
        due_day = self.bill_due_day.get()
        category = self.bill_category.get()
        
        # Validate inputs
        if not name or not amount or not due_day:
            messagebox.showerror("Error", "Please fill in all required fields")
            return
        
        try:
            amount_float = float(amount)
            if amount_float <= 0:
                messagebox.showerror("Error", "Amount must be greater than 0")
                return
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid number for amount")
            return
        
        try:
            due_day_int = int(due_day)
            if due_day_int < 1 or due_day_int > 31:
                messagebox.showerror("Error", "Due day must be between 1 and 31")
                return
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid number for due day (1-31)")
            return
        
        # Insert into database
        query = """
            INSERT INTO bills (name, amount, due_day, category, is_active)
            VALUES (?, ?, ?, ?, 1)
        """
        self.db.execute_query(query, (name, amount_float, due_day_int, category))
        
        # Show success message
        messagebox.showinfo("Success", f"Bill '{name}' added successfully!")
        
        # Clear form and refresh data
        self.clear_bill_form()
        self.load_bills()
        
        # Update status
        self.status_label.config(text=f"Bill added: {name} - ${amount_float:.2f}")
    
    def clear_bill_form(self):
        """Clear the bill form"""
        self.bill_name.set("")
        self.bill_amount.set("")
        self.bill_due_day.set("")
        self.bill_category.set(self.categories[0])
    
    def mark_bill_paid(self):
        """Mark the selected bill as paid"""
        # Get selected item
        selected_item = self.bills_tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a bill to mark as paid")
            return
        
        # Get bill ID
        item = self.bills_tree.item(selected_item[0])
        bill_id = item['values'][0]
        
        # Update database
        query = "UPDATE bills SET is_active = 0 WHERE id = ?"
        self.db.execute_query(query, (bill_id,))
        
        # Refresh data
        self.load_bills()
        
        # Update status
        self.status_label.config(text=f"Bill marked as paid")
    
    def delete_bill(self):
        """Delete the selected bill"""
        # Get selected item
        selected_item = self.bills_tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a bill to delete")
            return
        
        # Get bill ID
        item = self.bills_tree.item(selected_item[0])
        bill_id = item['values'][0]
        bill_name = item['values'][1]
        
        # Confirm deletion
        if messagebox.askyesno("Confirm", f"Are you sure you want to delete bill '{bill_name}'?"):
            # Delete from database
            query = "DELETE FROM bills WHERE id = ?"
            self.db.execute_query(query, (bill_id,))
            
            # Refresh data
            self.load_bills()
            
            # Update status
            self.status_label.config(text=f"Bill deleted: {bill_name}")
    
    def add_savings_goal(self):
        """Add a new savings goal"""
        # Get values from form
        name = self.goal_name.get()
        target = self.goal_target.get()
        current = self.goal_current.get()
        target_date = self.goal_date.get()
        
        # Validate inputs
        if not name or not target:
            messagebox.showerror("Error", "Please fill in at least name and target amount")
            return
        
        try:
            target_float = float(target)
            if target_float <= 0:
                messagebox.showerror("Error", "Target amount must be greater than 0")
                return
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid number for target amount")
            return
        
        try:
            current_float = float(current) if current else 0
            if current_float < 0:
                messagebox.showerror("Error", "Current amount cannot be negative")
                return
            if current_float > target_float:
                messagebox.showerror("Error", "Current amount cannot exceed target amount")
                return
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid number for current amount")
            return
        
        # Validate date if provided
        if target_date:
            try:
                datetime.strptime(target_date, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid date in YYYY-MM-DD format")
                return
        
        # Insert into database
        query = """
            INSERT INTO savings_goals (name, target_amount, current_amount, target_date, created_date)
            VALUES (?, ?, ?, ?, ?)
        """
        created_date = datetime.now().strftime("%Y-%m-%d")
        self.db.execute_query(query, (name, target_float, current_float, target_date, created_date))
        
        # Show success message
        messagebox.showinfo("Success", f"Savings goal '{name}' added successfully!")
        
        # Clear form and refresh data
        self.clear_goal_form()
        self.load_savings_goals()
        self.update_dashboard_charts()
        
        # Update status
        self.status_label.config(text=f"Savings goal added: {name}")
    
    def clear_goal_form(self):
        """Clear the savings goal form"""
        self.goal_name.set("")
        self.goal_target.set("")
        self.goal_current.set("0")
        self.goal_date.set("")
    
    def update_goal_progress(self):
        """Update progress for the selected savings goal"""
        # Get selected item
        selected_item = self.goals_tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a goal to update")
            return
        
        # Get goal ID and current amount
        item = self.goals_tree.item(selected_item[0])
        goal_id = item['values'][0]
        current_str = item['values'][3]
        
        # Remove dollar sign and commas
        current_clean = current_str.replace('$', '').replace(',', '')
        current_amount = float(current_clean)
        
        # Ask for new amount
        new_amount = tk.simpledialog.askfloat("Update Progress", 
                                              f"Enter new current amount for '{item['values'][1]}':",
                                              initialvalue=current_amount)
        
        if new_amount is not None:
            # Get target amount
            target_str = item['values'][2]
            target_clean = target_str.replace('$', '').replace(',', '')
            target_amount = float(target_clean)
            
            # Validate
            if new_amount < 0:
                messagebox.showerror("Error", "Amount cannot be negative")
                return
            if new_amount > target_amount:
                if not messagebox.askyesno("Confirm", 
                                           "New amount exceeds target. Update anyway?"):
                    return
            
            # Update database
            query = "UPDATE savings_goals SET current_amount = ? WHERE id = ?"
            self.db.execute_query(query, (new_amount, goal_id))
            
            # Refresh data
            self.load_savings_goals()
            self.update_dashboard_charts()
            
            # Update status
            self.status_label.config(text=f"Goal progress updated: {item['values'][1]}")
    
    def delete_savings_goal(self):
        """Delete the selected savings goal"""
        # Get selected item
        selected_item = self.goals_tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a goal to delete")
            return
        
        # Get goal ID and name
        item = self.goals_tree.item(selected_item[0])
        goal_id = item['values'][0]
        goal_name = item['values'][1]
        
        # Confirm deletion
        if messagebox.askyesno("Confirm", f"Are you sure you want to delete goal '{goal_name}'?"):
            # Delete from database
            query = "DELETE FROM savings_goals WHERE id = ?"
            self.db.execute_query(query, (goal_id,))
            
            # Refresh data
            self.load_savings_goals()
            self.update_dashboard_charts()
            
            # Update status
            self.status_label.config(text=f"Savings goal deleted: {goal_name}")
    
    def check_bill_reminders(self):
        """Check for upcoming bill reminders"""
        # Get current day
        current_day = datetime.now().day
        
        # Query for bills due in next 3 days
        query = """
            SELECT name, amount, due_day
            FROM bills
            WHERE is_active = 1 
            AND due_day >= ? 
            AND due_day <= ? 
            AND due_day != ?
        """
        
        # Check for bills due today
        bills_due_today = self.db.execute_query(query, (current_day, current_day, current_day - 1))
        
        # Check for bills due in next 3 days
        bills_due_soon = self.db.execute_query(query, (current_day + 1, current_day + 3, current_day))
        
        # Show reminders if any
        reminders = []
        
        if bills_due_today:
            for bill in bills_due_today:
                reminders.append(f"⚠️ {bill[0]} (${bill[1]:.2f}) is due TODAY!")
        
        if bills_due_soon:
            for bill in bills_due_soon:
                days_until = bill[2] - current_day
                reminders.append(f"📅 {bill[0]} (${bill[1]:.2f}) is due in {days_until} day(s)")
        
        if reminders:
            reminder_text = "Bill Reminders:\n" + "\n".join(reminders)
            messagebox.showinfo("Bill Reminders", reminder_text)
    
    def browse_file(self):
        """Browse for a text file to parse"""
        filename = filedialog.askopenfilename(
            title="Select receipt text file",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if filename:
            self.file_path.set(filename)
    
    def parse_receipt(self):
        """Parse a receipt text file"""
        filename = self.file_path.get()
        
        if not filename or not os.path.exists(filename):
            messagebox.showerror("Error", "Please select a valid file")
            return
        
        try:
            # Read file
            with open(filename, 'r') as f:
                content = f.read()
            
            # Parse content
            parsed_data = self.parse_receipt_content(content)
            
            # Display results
            self.results_text.delete(1.0, tk.END)
            
            if parsed_data:
                self.results_text.insert(1.0, "Parsed Receipt Data:\n")
                self.results_text.insert(tk.END, "=" * 40 + "\n\n")
                
                total_amount = 0
                for i, (amount, category, description) in enumerate(parsed_data, 1):
                    self.results_text.insert(tk.END, f"{i}. Amount: ${amount:.2f}\n")
                    self.results_text.insert(tk.END, f"   Category: {category}\n")
                    self.results_text.insert(tk.END, f"   Description: {description}\n")
                    self.results_text.insert(tk.END, "-" * 30 + "\n")
                    total_amount += amount
                
                self.results_text.insert(tk.END, f"\nTotal: ${total_amount:.2f}\n")
                
                # Store parsed data for later use
                self.parsed_expenses = parsed_data
                
                # Update status
                self.status_label.config(text=f"Receipt parsed: {len(parsed_data)} items found")
            else:
                self.results_text.insert(1.0, "No data could be parsed from the file.\n")
                self.results_text.insert(tk.END, "Try a different format or enter data manually.")
                self.parsed_expenses = []
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to parse file: {str(e)}")
    
    def parse_receipt_content(self, content):
        """Parse receipt content to extract expenses"""
        # This is a simple parser that looks for patterns in text
        # In a real application, you would use more sophisticated parsing
        
        parsed_items = []
        
        # Look for amounts (patterns like $10.50, 10.50, USD 10.50)
        amount_patterns = [
            r'\$(\d+\.\d{2})',  # $10.50
            r'USD\s*(\d+\.\d{2})',  # USD 10.50
            r'(\d+\.\d{2})\s*(?=USD|dollars)',  # 10.50 USD
            r'TOTAL.*?(\d+\.\d{2})',  # TOTAL: 10.50
            r'Amount.*?(\d+\.\d{2})',  # Amount: 10.50
        ]
        
        # Find all amounts in text
        amounts = []
        for pattern in amount_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                try:
                    amount = float(match)
                    if amount > 0 and amount < 10000:  # Reasonable range for an expense
                        amounts.append(amount)
                except ValueError:
                    continue
        
        # Remove duplicates and sort
        amounts = list(set(amounts))
        amounts.sort(reverse=True)
        
        # For each amount, try to find a description
        lines = content.split('\n')
        
        for amount in amounts[:10]:  # Limit to first 10 amounts
            # Find the line containing this amount
            amount_str = f"{amount:.2f}"
            description = ""
            
            for line in lines:
                if amount_str in line or f"${amount:.2f}" in line:
                    # Clean up the line to get description
                    description = line.replace(amount_str, "").replace(f"${amount:.2f}", "")
                    description = description.strip(" :;-")
                    break
            
            # If no description found, use a generic one
            if not description:
                description = "Receipt item"
            
            # Determine category based on description keywords
            category = self.determine_category_from_text(description)
            
            parsed_items.append((amount, category, description))
        
        return parsed_items
    
    def determine_category_from_text(self, text):
        """Determine category based on text keywords"""
        text_lower = text.lower()
        
        category_keywords = {
            "Food & Dining": ["restaurant", "cafe", "coffee", "food", "meal", "dinner", "lunch", "breakfast", "groceries", "supermarket", "bakery"],
            "Transportation": ["gas", "fuel", "uber", "taxi", "bus", "train", "metro", "parking", "toll", "car", "transport"],
            "Shopping": ["store", "shop", "mall", "clothing", "electronics", "amazon", "walmart", "target", "purchase", "buy"],
            "Entertainment": ["movie", "cinema", "netflix", "spotify", "game", "concert", "theater", "entertainment", "fun"],
            "Bills & Utilities": ["bill", "utility", "electric", "water", "internet", "phone", "electricity", "gas bill", "utility bill"],
            "Healthcare": ["pharmacy", "drugstore", "medicine", "doctor", "hospital", "medical", "health", "dental"],
            "Education": ["book", "course", "tuition", "school", "university", "education", "learning", "training"],
            "Personal Care": ["haircut", "salon", "spa", "gym", "fitness", "beauty", "personal care", "wellness"],
            "Travel": ["hotel", "flight", "airline", "travel", "vacation", "trip", "airbnb"],
        }
        
        for category, keywords in category_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    return category
        
        return "Other"
    
    def add_parsed_expenses(self):
        """Add parsed expenses to the database"""
        if not hasattr(self, 'parsed_expenses') or not self.parsed_expenses:
            messagebox.showwarning("Warning", "No parsed expenses to add")
            return
        
        # Add each parsed expense
        added_count = 0
        today = datetime.now().strftime("%Y-%m-%d")
        
        for amount, category, description in self.parsed_expenses:
            # Insert into database
            query = """
                INSERT INTO expenses (date, category, amount, description, payment_method)
                VALUES (?, ?, ?, ?, ?)
            """
            self.db.execute_query(query, (today, category, amount, description, "Receipt"))
            added_count += 1
        
        # Show success message
        messagebox.showinfo("Success", f"{added_count} expenses added from receipt!")
        
        # Clear parsed data
        self.parsed_expenses = []
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(1.0, "Expenses added successfully!\n\n")
        self.results_text.insert(tk.END, "You can parse another receipt or close this tab.")
        
        # Refresh data
        self.load_recent_expenses()
        self.load_budgets()
        self.update_dashboard_charts()
        self.update_insights()
        
        # Update status
        self.status_label.config(text=f"Added {added_count} expenses from receipt")
    
    def export_data(self):
        """Export data in selected format"""
        # Get export options
        export_format = self.export_format.get()
        start_date = self.export_start_date.get()
        end_date = self.export_end_date.get()
        
        # Validate date range
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.strptime(end_date, "%Y-%m-%d")
            
            if start > end:
                messagebox.showerror("Error", "Start date must be before end date")
                return
        except ValueError:
            messagebox.showerror("Error", "Please enter valid dates in YYYY-MM-DD format")
            return
        
        # Ask for save location
        if export_format == "csv":
            filetypes = [("CSV files", "*.csv"), ("All files", "*.*")]
            default_ext = ".csv"
        elif export_format == "json":
            filetypes = [("JSON files", "*.json"), ("All files", "*.*")]
            default_ext = ".json"
        else:  # excel
            filetypes = [("Excel files", "*.xlsx"), ("All files", "*.*")]
            default_ext = ".xlsx"
        
        filename = filedialog.asksaveasfilename(
            title="Save export file",
            defaultextension=default_ext,
            filetypes=filetypes
        )
        
        if not filename:
            return  # User cancelled
        
        try:
            # Collect data to export
            export_data = {}
            
            # Export expenses if selected
            if self.export_expenses.get():
                query = """
                    SELECT date, category, amount, description, payment_method
                    FROM expenses
                    WHERE date BETWEEN ? AND ?
                    ORDER BY date
                """
                expenses = self.db.execute_query(query, (start_date, end_date))
                export_data['expenses'] = expenses
            
            # Export budgets if selected
            if self.export_budgets.get():
                query = "SELECT category, monthly_limit, created_date FROM budgets"
                budgets = self.db.execute_query(query)
                export_data['budgets'] = budgets
            
            # Export bills if selected
            if self.export_bills.get():
                query = "SELECT name, amount, due_day, category, is_active FROM bills"
                bills = self.db.execute_query(query)
                export_data['bills'] = bills
            
            # Export savings goals if selected
            if self.export_savings.get():
                query = "SELECT name, target_amount, current_amount, target_date, created_date FROM savings_goals"
                savings = self.db.execute_query(query)
                export_data['savings_goals'] = savings
            
            # Export based on format
            if export_format == "csv":
                self.export_to_csv(filename, export_data, start_date, end_date)
            elif export_format == "json":
                self.export_to_json(filename, export_data, start_date, end_date)
            else:  # excel
                self.export_to_excel(filename, export_data, start_date, end_date)
            
            # Show success message
            messagebox.showinfo("Success", f"Data exported successfully to {filename}")
            
            # Update export history
            self.update_export_history(filename, export_format, start_date, end_date)
            self.load_export_history()
            
            # Update status
            self.status_label.config(text=f"Data exported to {os.path.basename(filename)}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export data: {str(e)}")
    
    def export_to_csv(self, filename, data, start_date, end_date):
        """Export data to CSV format"""
        with open(filename, 'w', newline='') as f:
            writer = csv.writer(f)
            
            # Write header
            writer.writerow(["Personal Finance Tracker Export"])
            writer.writerow([f"Date Range: {start_date} to {end_date}"])
            writer.writerow([f"Export Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"])
            writer.writerow([])
            
            # Write each dataset
            for dataset_name, dataset in data.items():
                writer.writerow([dataset_name.upper()])
                writer.writerow([])
                
                if dataset:
                    # Write headers (get from first row)
                    headers = self.get_headers_for_dataset(dataset_name)
                    writer.writerow(headers)
                    
                    # Write data
                    for row in dataset:
                        writer.writerow(row)
                else:
                    writer.writerow(["No data available"])
                
                writer.writerow([])
                writer.writerow([])
    
    def export_to_json(self, filename, data, start_date, end_date):
        """Export data to JSON format"""
        # Convert to dictionary format
        export_dict = {
            "metadata": {
                "export_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "date_range": f"{start_date} to {end_date}",
                "source": "Personal Finance Tracker"
            },
            "data": {}
        }
        
        # Add each dataset
        for dataset_name, dataset in data.items():
            headers = self.get_headers_for_dataset(dataset_name)
            
            # Convert to list of dictionaries
            dict_list = []
            for row in dataset:
                dict_list.append(dict(zip(headers, row)))
            
            export_dict["data"][dataset_name] = dict_list
        
        # Write to file
        with open(filename, 'w') as f:
            json.dump(export_dict, f, indent=2)
    
    def export_to_excel(self, filename, data, start_date, end_date):
        """Export data to Excel format"""
        # Create a Pandas Excel writer
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Write metadata sheet
            metadata = pd.DataFrame({
                'Field': ['Export Date', 'Date Range', 'Source'],
                'Value': [
                    datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    f'{start_date} to {end_date}',
                    'Personal Finance Tracker'
                ]
            })
            metadata.to_excel(writer, sheet_name='Metadata', index=False)
            
            # Write each dataset to a separate sheet
            for dataset_name, dataset in data.items():
                if dataset:
                    headers = self.get_headers_for_dataset(dataset_name)
                    df = pd.DataFrame(dataset, columns=headers)
                    df.to_excel(writer, sheet_name=dataset_name.capitalize(), index=False)
                else:
                    # Create empty sheet with message
                    df = pd.DataFrame({'Message': ['No data available']})
                    df.to_excel(writer, sheet_name=dataset_name.capitalize(), index=False)
    
    def get_headers_for_dataset(self, dataset_name):
        """Get headers for a dataset"""
        headers_map = {
            'expenses': ['Date', 'Category', 'Amount', 'Description', 'Payment Method'],
            'budgets': ['Category', 'Monthly Limit', 'Created Date'],
            'bills': ['Name', 'Amount', 'Due Day', 'Category', 'Is Active'],
            'savings_goals': ['Name', 'Target Amount', 'Current Amount', 'Target Date', 'Created Date']
        }
        
        return headers_map.get(dataset_name, [])
    
    def update_export_history(self, filename, export_format, start_date, end_date):
        """Update export history file"""
        history_entry = f"{datetime.now().strftime('%Y-%m-%d %H:%M')} | {export_format.upper()} | {start_date} to {end_date} | {os.path.basename(filename)}"
        
        # Append to history file
        with open("export_history.txt", "a") as f:
            f.write(history_entry + "\n")

# ============================================
# MAIN ENTRY POINT
# ============================================

def main():
    """Main entry point for the application"""
    # Create the main window
    root = tk.Tk()
    
    # Create and run the application
    app = FinanceTrackerApp(root)
    
    # Center the window on screen
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    # Start the main event loop
    root.mainloop()

if __name__ == "__main__":
    main()