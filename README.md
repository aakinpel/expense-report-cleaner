# Expense Report Cleaner

CLI that takes messy exported expense CSVs (mixed date formats, duplicate
rows, inconsistent merchant names) and produces a clean, categorized file
plus a monthly summary.

```bash
pip install -r requirements.txt
python cleaner.py raw_expenses.csv --out clean.csv --summary
```

Built because every bank export I've ever downloaded was broken in a
slightly different way.
