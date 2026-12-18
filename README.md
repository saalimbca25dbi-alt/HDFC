# HDFC Retail Banking Analytics

Student: Muhammed Salim
Course/Batch: BCA AI and Data science

## Project Question

Which customers may leave, which loans may default, and what should the bank prioritize?

## About

Classroom project using synthetic banking data.
This is not real HDFC Bank data or records about real people.

## Repository Structure

- `data/raw/` - Raw datasets (not committed)
- `data/processed/` - Processed datasets (not committed)
- `sql/` - Data cleaning views and feature engineering SQL scripts
- `sql/setup/` - SQL setup scripts (including `practice_db_build.sql`)
- `sql/practice/` - SQL practice files
- `backups/` - Local backups (not committed)
- `notebooks/` - Jupyter notebooks (`00_repository_verification.ipynb`, `sql_runner.ipynb`)
- `reports/` - Analysis scope, data dictionary, metric definitions, summary, and validation workbooks
- `reports/figures/` - Exported report visuals (`ER_Diagram_HDFC.png`)
- `scripts/` - Repository verification scripts (`verify_repository.py`)
- `dashboard/` - Streamlit dashboard (`app.py`)
- `evidence/` - Submission evidence screenshots

## Tools

Python, Git, GitHub, Jupyter, SQL/MySQL, SQLite, pandas, NumPy, SciPy, Matplotlib, scikit-learn, SQLAlchemy, PyMySQL, Streamlit, Plotly, and openpyxl.

## Setup

1. Create a virtual environment:

   ```bat
   python -m venv .venv
   ```

2. Activate it on Windows:

   ```bat
   .venv\Scripts\activate
   ```

3. Install dependencies:

   ```bat
   pip install -r requirements.txt
   ```

4. Verify the repository structure:

   ```bat
   python scripts/verify_repository.py
   ```

5. Run the dashboard:

   ```bat
   streamlit run dashboard/app.py
   ```

## Data

Synthetic CSV files are supplied separately and are not committed to GitHub.

## Progress

- Repository setup, `.gitignore` rules, and environment verification completed.
- Data dictionary, analysis scope, and ER diagram completed.
- SQL cleaning views and `customer_features` table scripts added.
- Interactive Streamlit Credit Risk Dashboard implemented in `dashboard/app.py`.
