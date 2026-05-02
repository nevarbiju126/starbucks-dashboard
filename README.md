# Starbucks Nutrition Dashboard

A Streamlit dashboard for exploring Starbucks menu nutrition data across drinks and food items. The app uses the included CSV files to analyze calories, sugar, caffeine, fat, protein, preparation styles, and beverage categories.

## Project Files

- `app.py` - Main Streamlit dashboard.
- `requirements.txt` - Python packages needed to run the app.
- `run_dashboard.ps1` - PowerShell helper that creates/uses `.venv` and launches Streamlit.
- `starbucks_drinkMenu_expanded.csv` - Expanded drink nutrition dataset.
- `starbucks-menu-nutrition-drinks.csv` - Additional drink nutrition dataset.
- `starbucks-menu-nutrition-food.csv` - Food nutrition dataset.
- `Untitled.ipynb` - Original notebook analysis.

## Features

- Sidebar filters for drink category, preparation style, maximum calories, metric, and top item count.
- KPI cards for filtered drinks, average calories, sugar, and caffeine.
- Top drink rankings by calories, sugar, caffeine, protein, fat, or sodium.
- Category average charts and calorie distribution box plots.
- Sugar vs calories scatter plot with caffeine sizing.
- Radar comparison for selected drinks.
- Food vs drink calorie comparison.
- Download button for filtered drink data.

## Run Locally

Install Python 3 first, then run these commands from the project folder:

```powershell
cd "C:\Users\Neva\Downloads\Python Project"
powershell -ExecutionPolicy Bypass -File .\run_dashboard.ps1
```

The script will create a local `.venv`, install dependencies inside it, and start the Streamlit app.

If you prefer manual commands:

```powershell
cd "C:\Users\Neva\Downloads\Python Project"
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Notes

- Dependencies are installed only inside `.venv`.
- The app expects the CSV files to stay in the same folder as `app.py`.
- If `py -3` says `No installed Python found`, install Python 3 and run the command again.

## Upload To GitHub

After installing Git, create a new empty repository on GitHub, then run:

```powershell
cd "C:\Users\Neva\Downloads\Python Project"
git init
git add app.py requirements.txt run_dashboard.ps1 README.md *.csv Untitled.ipynb
git commit -m "Add Starbucks nutrition Streamlit dashboard"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPO-NAME.git
git push -u origin main
```

Replace `YOUR-USERNAME` and `YOUR-REPO-NAME` with your GitHub username and repository name.
