import csv
import sqlite3
import os
import sys
import random

DB_NAME = "recipebank.db"
TABLE_NAME = "recipes"
CSV_FILE = "recipe.csv"

def create_table(cursor, columns):
    # columns: list of column names from CSV
    columns_sql = ", ".join([f'"{col}" TEXT' for col in columns])
    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            {columns_sql}
        )
    """)

def import_csv_to_db(cursor, columns):
    with open(CSV_FILE, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            placeholders = ", ".join(["?"] * len(columns))
            columns_str = ", ".join([f'"{col}"' for col in columns])
            sql = f'INSERT INTO {TABLE_NAME} ({columns_str}) VALUES ({placeholders})'
            values = [row[col] for col in columns]
            cursor.execute(sql, values)

def get_columns_from_csv():
    with open(CSV_FILE, newline='', encoding='utf-8') as csvfile:
        reader = csv.reader(csvfile)
        return next(reader)

def pick_random_recipe(cursor, columns):
    columns_str = ", ".join([f'"{col}"' for col in columns])
    sql = f'SELECT {columns_str} FROM {TABLE_NAME} ORDER BY RANDOM() LIMIT 1'
    cursor.execute(sql)
    return cursor.fetchone()

def main():
    # Connect to SQLite
    db = sqlite3.connect(DB_NAME)
    cursor = db.cursor()

    # Prepare Table
    columns = get_columns_from_csv()
    create_table(cursor, columns)

    # Import CSV if table is empty
    cursor.execute(f"SELECT COUNT(*) FROM {TABLE_NAME}")
    if cursor.fetchone()[0] == 0:
        import_csv_to_db(cursor, columns)
        db.commit()

    # CLI interface
    print("Available columns:", ", ".join(columns))
    print("Enter columns to display (comma separated), or leave blank for all:")
    user_input = input("> ").strip()
    if user_input:
        selected_columns = [col.strip() for col in user_input.split(",") if col.strip() in columns]
        if not selected_columns:
            print("No valid columns selected. Exiting.")
            sys.exit(1)
    else:
        selected_columns = columns

    recipe = pick_random_recipe(cursor, selected_columns)
    print("\nRandom Recipe:")
    for col, val in zip(selected_columns, recipe):
        print(f"{col}: {val}")

    cursor.close()
    db.close()

if __name__ == "__main__":
    main()