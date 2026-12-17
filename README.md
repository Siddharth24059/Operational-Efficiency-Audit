# Operational Efficiency Audit

A portfolio-ready business operations analytics project built with Python, Pandas, Streamlit and Plotly, with starter SQL and Power BI materials.

## What's improved
- Executive dashboard with six KPIs
- Department and date filters
- Target-based KPI comparisons
- Department audit table with status
- Monthly cost and workload trends
- Cost contribution and productivity views
- Quality, utilization, processing-time and delay analysis
- Automatic rule-based audit findings and suggested actions
- Searchable data explorer and filtered CSV export
- MySQL starter queries and Power BI DAX measures

## Dataset
`data/operations_data.csv` contains 900 synthetic sample records spanning 2025–2026. It is generated for demonstration and learning. Do not present it as actual company data.

## Run on Windows (PowerShell)
Open this folder in VS Code, then run:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

If PowerShell blocks activation, use Command Prompt:
```bat
venv\Scripts\activate.bat
```
Then install and run the same commands.

