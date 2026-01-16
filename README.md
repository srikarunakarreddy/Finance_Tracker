# 💰 Personal Finance Tracker with Budget Insights

A comprehensive desktop application for managing personal finances, tracking expenses, setting budgets, and gaining valuable financial insights. Built with Python and Tkinter, featuring an intuitive GUI and powerful analytics capabilities.


## 📸 Features Overview

### Core Features
- **💸 Expense Tracking** - Log and categorize all your expenses with detailed descriptions
- **📊 Budget Management** - Set monthly budgets per category and track spending limits
- **📅 Bill Reminders** - Never miss a payment with automated bill reminders
- **🎯 Savings Goals** - Set and track progress toward your financial goals
- **📈 Visual Analytics** - Interactive charts and graphs for spending insights
- **🧾 Receipt Parser** - Extract expense data from text receipts automatically
- **📁 Data Export** - Export your financial data in CSV, JSON, or Excel formats
- **🔮 Spending Predictions** - AI-powered predictions for end-of-month spending

### Advanced Capabilities
- Real-time budget alerts and notifications
- Multi-category spending analysis
- Historical trend tracking (6-month view)
- Payment method tracking
- Customizable expense categories
- Dark/Light themed professional UI
- SQLite database for reliable data storage

## 🚀 Quick Start

### Prerequisites

Make sure you have Python 3.8 or higher installed on your system.

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/srikarunakarreddy/Finance_Tracker.git
cd Finance_Tracker
```

2. **Install required dependencies**
```bash
pip install pandas matplotlib numpy openpyxl
```

3. **Run the application**
```bash
python financial_tracker.py
```

That's it! The application will automatically create the necessary database on first run.

## 📦 Dependencies

The application requires the following Python packages:

```txt
pandas>=1.3.0
matplotlib>=3.4.0
numpy>=1.21.0
openpyxl>=3.0.9
```

**Standard library modules used:**
- tkinter (usually included with Python)
- sqlite3 (included with Python)
- datetime, calendar, collections, re, json, csv, os, pathlib

## 🎯 How to Use

### 1. Dashboard Tab
- View your monthly financial overview at a glance
- See summary cards for spending, budget, and savings
- Analyze spending trends with interactive charts
- Monitor your financial health in real-time

### 2. Log Expense Tab
- Click "Log Expense" tab
- Fill in the expense details:
  - Date (defaults to today)
  - Category (Food, Transport, Shopping, etc.)
  - Amount
  - Payment method
  - Description (optional)
- Click "Add Expense" to save
- View recent expenses in the table below

### 3. Budget Management
- Navigate to the "Budgets" tab
- Select a category and set a monthly limit
- Click "Set Budget" to save
- Monitor spending vs. budget in the overview table
- Get automatic alerts when approaching limits

### 4. Bill Reminders
- Go to "Bill Reminders" tab
- Add recurring bills with:
  - Bill name
  - Amount
  - Due day (1-31)
  - Category
- Mark bills as paid when completed
- Receive automatic reminders 3 days before due date

### 5. Savings Goals
- Open "Savings Goals" tab
- Create goals with:
  - Goal name (e.g., "Emergency Fund")
  - Target amount
  - Current saved amount
  - Target date (optional)
- Update progress as you save
- Track percentage completion

### 6. Financial Insights
- Visit the "Insights" tab
- Select time period (Month/3 Months/Year)
- View detailed statistics:
  - Total spending
  - Average transaction size
  - Top spending category
  - Budget comparison
- Get spending predictions based on current trends

### 7. Receipt Parser
- Go to "Receipt Parser" tab
- Click "Browse" to select a text receipt file
- Click "Parse Receipt" to extract data
- Review parsed expenses
- Click "Add to Expenses" to import

### 8. Export Data
- Navigate to "Export Data" tab
- Select export format (CSV/JSON/Excel)
- Choose date range
- Select data types to export
- Click "Export Data" and choose save location

## 📊 Database Structure

The application uses SQLite with the following tables:

### expenses
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key |
| date | TEXT | Expense date (YYYY-MM-DD) |
| category | TEXT | Expense category |
| amount | REAL | Expense amount |
| description | TEXT | Optional description |
| payment_method | TEXT | Payment method used |

### budgets
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key |
| category | TEXT | Category name (unique) |
| monthly_limit | REAL | Budget limit |
| created_date | TEXT | Creation date |

### bills
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key |
| name | TEXT | Bill name |
| amount | REAL | Bill amount |
| due_day | INTEGER | Day of month (1-31) |
| category | TEXT | Bill category |
| is_active | INTEGER | Active status (1/0) |

### savings_goals
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key |
| name | TEXT | Goal name |
| target_amount | REAL | Target amount |
| current_amount | REAL | Current saved |
| target_date | TEXT | Target completion date |
| created_date | TEXT | Creation date |

### income
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key |
| date | TEXT | Income date |
| source | TEXT | Income source |
| amount | REAL | Income amount |
| description | TEXT | Optional description |

## 🎨 Categories

**Default expense categories:**
- 🍔 Food & Dining
- 🚗 Transportation
- 🛍️ Shopping
- 🎬 Entertainment
- 💡 Bills & Utilities
- 🏥 Healthcare
- 📚 Education
- 💅 Personal Care
- ✈️ Travel
- 📦 Other

## 💡 Tips for Best Results

1. **Log expenses daily** - Don't wait until the end of the month
2. **Set realistic budgets** - Base them on your actual spending patterns
3. **Review insights weekly** - Stay aware of your spending trends
4. **Use categories consistently** - Makes analysis more accurate
5. **Update savings goals regularly** - Keep motivation high
6. **Export data monthly** - Keep backups of your financial records
7. **Check bill reminders** - The app will alert you on startup

## 🔒 Data Privacy & Security

- All data is stored **locally** on your computer
- No internet connection required
- No data sharing or cloud sync
- Database file: `finance_tracker.db` in the application directory
- You have complete control over your financial data

## 🛠️ Customization

### Adding Custom Categories
Open the `financial_tracker.py` file and modify the `categories` list around line 70:

```python
self.categories = [
    "Your Custom Category",
    "Another Category",
    # ... add more
]
```

### Changing Color Scheme
Modify the `colors` dictionary around line 85:

```python
self.colors = {
    "primary": "#4a6fa5",      # Main color
    "secondary": "#166088",    # Secondary color
    "accent": "#49BEAA",       # Accent color
    "background": "#f0f2f5",   # Background
    "card_bg": "#ffffff",      # Card background
    "text": "#333333"          # Text color
}
```

## 📈 Future Enhancements

Planned features for future releases:
- [ ] Multi-currency support
- [ ] Recurring expense automation
- [ ] Income tracking and analysis
- [ ] Tax category tagging
- [ ] Mobile app companion
- [ ] Cloud backup integration
- [ ] Advanced AI predictions
- [ ] Custom report templates
- [ ] Investment tracking
- [ ] Debt management tools

## 🐛 Troubleshooting

### Application won't start
- Ensure Python 3.8+ is installed: `python --version`
- Verify all dependencies are installed: `pip install -r requirements.txt`
- Check for error messages in the terminal

### Charts not displaying
- Install matplotlib: `pip install matplotlib`
- Restart the application

### Database errors
- Delete `finance_tracker.db` to reset (backup first!)
- The app will create a fresh database on next startup

### Export fails
- Ensure you have write permissions in the export directory
- For Excel export, verify openpyxl is installed: `pip install openpyxl`

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/AmazingFeature`
3. Commit your changes: `git commit -m 'Add some AmazingFeature'`
4. Push to the branch: `git push origin feature/AmazingFeature`
5. Open a Pull Request

## 👨‍💻 Author

**Sri Karunakar Reddy Avuthu**
- GitHub: [@srikarunakarreddy](https://github.com/srikarunakarreddy/Finance_Tracker)

## 🙏 Acknowledgments

- Built with Python and Tkinter
- Charts powered by Matplotlib
- Data processing with Pandas
- Icons: Unicode emoji characters

## 📞 Support

If you encounter any issues or have questions:
1. Check the [Issues](https://github.com/srikarunakarreddy/Finance_Tracker/issues) page
2. Create a new issue with detailed information

---

⭐ If you find this project helpful, please consider giving it a star on GitHub!

**Happy budgeting! 💰📊**