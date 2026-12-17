# Power BI Measures (DAX)

Create these measures after importing `operations_data.csv` into Power BI.

```DAX
Total Cost = SUM(operations_data[operational_cost])

Total Tasks = SUM(operations_data[tasks_completed])

Delayed Tasks = SUM(operations_data[delayed_tasks])

Delay Rate % = DIVIDE([Delayed Tasks], [Total Tasks], 0) * 100

Average Quality = AVERAGE(operations_data[quality_score])

Average Utilization = AVERAGE(operations_data[resource_utilization_pct])

Tasks per Work Hour =
DIVIDE([Total Tasks], SUM(operations_data[hours_worked]), 0)

Cost per Task = DIVIDE([Total Cost], [Total Tasks], 0)

Average Customer Satisfaction =
AVERAGE(operations_data[customer_satisfaction])
```

Suggested report pages:
1. Executive Overview: KPI cards, monthly cost trend, cost by department.
2. Department Audit: delay rate, quality, cost per task, utilization.
3. Trends: monthly performance and processing-time analysis.

Note: Format cost measures as Indian Rupees and percentage measures as percentages.
