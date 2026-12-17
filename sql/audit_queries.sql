-- Operational Efficiency Audit: starter SQL analysis
-- Compatible with MySQL 8+

CREATE DATABASE IF NOT EXISTS operational_audit;
USE operational_audit;

-- Create a table matching data/operations_data.csv.
CREATE TABLE IF NOT EXISTS operations_data (
    record_id VARCHAR(20) PRIMARY KEY,
    date DATE,
    department VARCHAR(50),
    employees INT,
    tasks_completed INT,
    hours_worked DECIMAL(10,1),
    operational_cost DECIMAL(12,2),
    avg_processing_time_hours DECIMAL(8,2),
    delayed_tasks INT,
    quality_score DECIMAL(5,1),
    resource_utilization_pct DECIMAL(5,1),
    customer_satisfaction DECIMAL(3,2)
);

-- 1. Department KPI summary
SELECT department,
       SUM(tasks_completed) AS total_tasks,
       ROUND(SUM(operational_cost),2) AS total_cost,
       ROUND(SUM(operational_cost)/SUM(tasks_completed),2) AS cost_per_task,
       ROUND(SUM(delayed_tasks)/SUM(tasks_completed)*100,2) AS delay_rate_pct,
       ROUND(AVG(quality_score),2) AS avg_quality
FROM operations_data
GROUP BY department
ORDER BY total_cost DESC;

-- 2. Monthly cost and workload trend
SELECT DATE_FORMAT(date,'%Y-%m') AS month,
       SUM(operational_cost) AS total_cost,
       SUM(tasks_completed) AS total_tasks
FROM operations_data
GROUP BY DATE_FORMAT(date,'%Y-%m')
ORDER BY month;

-- 3. Departments above a 12% delay-rate threshold
SELECT department,
       ROUND(SUM(delayed_tasks)/SUM(tasks_completed)*100,2) AS delay_rate_pct
FROM operations_data
GROUP BY department
HAVING delay_rate_pct > 12
ORDER BY delay_rate_pct DESC;

-- 4. Productivity by department
SELECT department,
       ROUND(SUM(tasks_completed)/SUM(hours_worked),2) AS tasks_per_work_hour
FROM operations_data
GROUP BY department
ORDER BY tasks_per_work_hour DESC;
