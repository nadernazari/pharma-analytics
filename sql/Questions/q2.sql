-- 2.Sales Value Growth Rate (GR) 1401 → 1402 Calculate the year-over-year growth rate of sales value.
;with T1 as (
select fps."year", sum(fps.sales_value ) Sales_value
from fact_pharma_sales fps 
group by fps."year"), 
T2 AS(
select 
year,Sales_value,
lag(Sales_value) over (order by year) previous_sales_value
from T1)
select year,
round(((Sales_value - previous_sales_value)/nullif(previous_sales_value,0)) * 100, 2) as Sales_Value_Growth
from T2