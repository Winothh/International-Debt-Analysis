USE debt_analysis;

-- ================================================================
-- SECTION 1 : BASIC QUERIES (Q1 – Q10)
-- ================================================================

-- Q1. Retrieve all distinct country names from the dataset.
SELECT DISTINCT country_name
FROM allcountry
ORDER BY country_name;

-- ----------------------------------------------------------------

-- Q2. Count the total number of countries available.
SELECT COUNT(DISTINCT country_code) AS total_countries
FROM allcountry;

-- ----------------------------------------------------------------

-- Q3. Find the total number of indicators present.
SELECT COUNT(DISTINCT series_code) AS total_indicators
FROM allcountry;

-- ----------------------------------------------------------------

-- Q4. Display the first 10 records of the dataset.
SELECT *
FROM allcountry
LIMIT 10;

-- ----------------------------------------------------------------

-- Q5. Calculate the total global debt.
SELECT ROUND(SUM(value), 2) AS total_global_debt_usd
FROM allcountry
WHERE value IS NOT NULL;

-- ----------------------------------------------------------------

-- Q6. List all unique indicator names.
SELECT DISTINCT series_name AS indicator_name
FROM allcountry
ORDER BY series_name;

-- ----------------------------------------------------------------

-- Q7. Find the number of records for each country.
SELECT country_name,
       COUNT(*) AS record_count
FROM allcountry
GROUP BY country_name
ORDER BY record_count DESC;

-- ----------------------------------------------------------------

-- Q8. Display all records where debt is greater than 1 billion USD.
SELECT country_name,
       series_name,
       year,
       ROUND(value, 2) AS debt_value
FROM allcountry
WHERE value > 1000000000
ORDER BY value DESC;

-- ----------------------------------------------------------------

-- Q9. Find the minimum, maximum, and average debt values.
SELECT
    ROUND(MIN(value), 2) AS min_debt,
    ROUND(MAX(value), 2) AS max_debt,
    ROUND(AVG(value), 2) AS avg_debt
FROM allcountry
WHERE value IS NOT NULL;

-- ----------------------------------------------------------------

-- Q10. Count total number of records in the dataset.
SELECT COUNT(*) AS total_records
FROM allcountry;


-- ================================================================
-- SECTION 2 : INTERMEDIATE QUERIES (Q11 – Q20)
-- ================================================================

-- Q11. Find the total debt for each country.
SELECT country_name,
       ROUND(SUM(value), 2) AS total_debt
FROM allcountry
WHERE value IS NOT NULL
GROUP BY country_name
ORDER BY total_debt DESC;

-- ----------------------------------------------------------------

-- Q12. Display the top 10 countries with the highest total debt.
SELECT country_name,
       ROUND(SUM(value), 2) AS total_debt
FROM allcountry
WHERE value IS NOT NULL
GROUP BY country_name
ORDER BY total_debt DESC
LIMIT 10;

-- ----------------------------------------------------------------

-- Q13. Find the average debt per country.
SELECT country_name,
       ROUND(AVG(value), 2) AS avg_debt
FROM allcountry
WHERE value IS NOT NULL
GROUP BY country_name
ORDER BY avg_debt DESC;

-- ----------------------------------------------------------------

-- Q14. Calculate total debt for each indicator.
SELECT series_name          AS indicator,
       ROUND(SUM(value), 2) AS total_debt
FROM allcountry
WHERE value IS NOT NULL
GROUP BY series_name
ORDER BY total_debt DESC;

-- ----------------------------------------------------------------

-- Q15. Identify the indicator contributing the highest total debt.
SELECT series_name          AS indicator,
       ROUND(SUM(value), 2) AS total_debt
FROM allcountry
WHERE value IS NOT NULL
GROUP BY series_name
ORDER BY total_debt DESC
LIMIT 1;

-- ----------------------------------------------------------------

-- Q16. Find the country with the lowest total debt.
SELECT country_name,
       ROUND(SUM(value), 2) AS total_debt
FROM allcountry
WHERE value IS NOT NULL
GROUP BY country_name
ORDER BY total_debt ASC
LIMIT 1;

-- ----------------------------------------------------------------

-- Q17. Calculate total debt for each country and indicator combination.
SELECT country_name,
       series_name          AS indicator,
       ROUND(SUM(value), 2) AS total_debt
FROM allcountry
WHERE value IS NOT NULL
GROUP BY country_name, series_name
ORDER BY country_name, total_debt DESC;

-- ----------------------------------------------------------------

-- Q18. Count how many indicators each country has.
SELECT country_name,
       COUNT(DISTINCT series_code) AS indicator_count
FROM allcountry
GROUP BY country_name
ORDER BY indicator_count DESC;

-- ----------------------------------------------------------------

-- Q19. Display countries whose total debt is above the global average.
SELECT country_name,
       ROUND(SUM(value), 2) AS total_debt
FROM allcountry
WHERE value IS NOT NULL
GROUP BY country_name
HAVING total_debt > (
    SELECT AVG(country_total)
    FROM (
        SELECT SUM(value) AS country_total
        FROM allcountry
        WHERE value IS NOT NULL
        GROUP BY country_name
    ) AS sub
)
ORDER BY total_debt DESC;

-- ----------------------------------------------------------------

-- Q20. Rank countries based on total debt (highest to lowest).
SELECT country_name,
       ROUND(SUM(value), 2)                        AS total_debt,
       RANK() OVER (ORDER BY SUM(value) DESC)      AS debt_rank
FROM allcountry
WHERE value IS NOT NULL
GROUP BY country_name
ORDER BY debt_rank;


-- ================================================================
-- SECTION 3 : ADVANCED QUERIES (Q21 – Q30)
-- ================================================================

-- Q21. Find the top 5 indicators contributing most to global debt.
SELECT series_name          AS indicator,
       ROUND(SUM(value), 2) AS total_debt
FROM allcountry
WHERE value IS NOT NULL
GROUP BY series_name
ORDER BY total_debt DESC
LIMIT 5;

-- ----------------------------------------------------------------

-- Q22. Calculate percentage contribution of each country
--      to total global debt.
SELECT country_name,
       ROUND(SUM(value), 2) AS total_debt,
       ROUND(
           SUM(value) * 100.0 / SUM(SUM(value)) OVER (),
       4) AS pct_contribution
FROM allcountry
WHERE value IS NOT NULL
GROUP BY country_name
ORDER BY pct_contribution DESC;

-- ----------------------------------------------------------------

-- Q23. Identify the top 3 countries for each indicator
--      based on total debt.
WITH ranked_countries AS (
    SELECT country_name,
           series_name AS indicator,
           ROUND(SUM(value), 2) AS total_debt,
           RANK() OVER (
               PARTITION BY series_name
               ORDER BY SUM(value) DESC
           ) AS rnk
    FROM allcountry
    WHERE value IS NOT NULL
    GROUP BY country_name, series_name
)
SELECT indicator,
       country_name,
       total_debt,
       rnk
FROM ranked_countries
WHERE rnk <= 3
ORDER BY indicator, rnk;

-- ----------------------------------------------------------------

-- Q24. Find the difference between maximum and minimum debt
--      for each country.
SELECT country_name,
       ROUND(MAX(value), 2)              AS max_debt,
       ROUND(MIN(value), 2)              AS min_debt,
       ROUND(MAX(value) - MIN(value), 2) AS debt_range
FROM allcountry
WHERE value IS NOT NULL
GROUP BY country_name
ORDER BY debt_range DESC;

-- ----------------------------------------------------------------

-- Q25. Create a view for the top 10 countries with highest debt.
CREATE OR REPLACE VIEW vw_top10_debt_countries AS
SELECT country_name,
       ROUND(SUM(value), 2) AS total_debt
FROM allcountry
WHERE value IS NOT NULL
GROUP BY country_name
ORDER BY total_debt DESC
LIMIT 10;

-- Query the view:
SELECT * FROM vw_top10_debt_countries;

-- ----------------------------------------------------------------

-- Q26. Categorize countries into High / Medium / Low debt.
SELECT country_name,
       ROUND(SUM(value), 2) AS total_debt,
       CASE
           WHEN SUM(value) >= 1000000000000 THEN 'High Debt'
           WHEN SUM(value) >=   10000000000 THEN 'Medium Debt'
           ELSE                                   'Low Debt'
       END AS debt_category
FROM allcountry
WHERE value IS NOT NULL
GROUP BY country_name
ORDER BY total_debt DESC;

-- ----------------------------------------------------------------

-- Q27. Use window functions to calculate cumulative debt
--      per country across years.
SELECT country_name,
       year,
       ROUND(SUM(value), 2) AS yearly_debt,
       ROUND(
           SUM(SUM(value)) OVER (
               PARTITION BY country_name
               ORDER BY year
               ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
           ),
       2) AS cumulative_debt
FROM allcountry
WHERE value IS NOT NULL
GROUP BY country_name, year
ORDER BY country_name, year;

-- ----------------------------------------------------------------

-- Q28. Find indicators where average debt is higher than
--      the overall average debt.
SELECT series_name          AS indicator,
       ROUND(AVG(value), 2) AS avg_indicator_debt
FROM allcountry
WHERE value IS NOT NULL
GROUP BY series_name
HAVING avg_indicator_debt > (
    SELECT AVG(value)
    FROM allcountry
    WHERE value IS NOT NULL
)
ORDER BY avg_indicator_debt DESC;

-- ----------------------------------------------------------------

-- Q29. Identify countries contributing more than 5%
--      of total global debt.
SELECT country_name,
       ROUND(SUM(value), 2) AS total_debt,
       ROUND(
           SUM(value) * 100.0 / SUM(SUM(value)) OVER (),
       4) AS pct_contribution
FROM allcountry
WHERE value IS NOT NULL
GROUP BY country_name
HAVING pct_contribution > 5
ORDER BY pct_contribution DESC;

-- ----------------------------------------------------------------

-- Q30. Find the most dominant indicator (highest debt contribution)
--      for each country.
WITH indicator_rank AS (
    SELECT country_name,
           series_name AS indicator,
           ROUND(SUM(value), 2) AS total_debt,
           RANK() OVER (
               PARTITION BY country_name
               ORDER BY SUM(value) DESC
           ) AS rnk
    FROM allcountry
    WHERE value IS NOT NULL
    GROUP BY country_name, series_name
)
SELECT country_name,
       indicator,
       total_debt
FROM indicator_rank
WHERE rnk = 1
ORDER BY total_debt DESC;

-- ================================================================
-- END OF 30 QUERIES
-- ================================================================
