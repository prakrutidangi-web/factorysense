-- Quality issue rate by plant
SELECT
    plant_id,
    COUNT(*) AS total_records,
    SUM(has_quality_issue) AS records_with_quality_issues,
    ROUND(SUM(has_quality_issue) * 100.0 / COUNT(*), 2) AS issue_rate_percent
FROM manufacturing_validated
GROUP BY plant_id
ORDER BY issue_rate_percent DESC;


-- Defect rate by product type
SELECT
    product_type,
    SUM(units_produced) AS total_units_produced,
    SUM(defective_units) AS total_defective_units,
    ROUND(SUM(defective_units) * 100.0 / SUM(units_produced), 2) AS defect_rate_percent
FROM clean_manufacturing_data
GROUP BY product_type
ORDER BY defect_rate_percent DESC;


-- Energy consumption by production stage
SELECT
    production_stage,
    SUM(energy_consumption_kwh) AS total_energy_consumption,
    SUM(units_produced) AS total_units_produced,
    ROUND(SUM(energy_consumption_kwh) / SUM(units_produced), 4) AS energy_per_unit
FROM clean_manufacturing_data
GROUP BY production_stage
ORDER BY energy_per_unit DESC;


-- Daily production trend
SELECT
    DATE(start_time) AS production_date,
    SUM(units_produced) AS daily_units_produced,
    SUM(defective_units) AS daily_defective_units,
    ROUND(SUM(defective_units) * 100.0 / SUM(units_produced), 2) AS daily_defect_rate
FROM clean_manufacturing_data
GROUP BY DATE(start_time)
ORDER BY production_date;