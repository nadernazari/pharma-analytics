-- 3.Sales Volume Growth Rate (GR) 1401 → 1402 Calculate the year-over-year growth rate of sales volume.
;with T1 as (
select fps."year", sum(fps.sales_volume ) sales_volume
from fact_pharma_sales fps 
group by fps."year"), 
T2 AS(
select 
year,sales_volume,
lag(sales_volume) over (order by year) previous_sales_volume
from T1)
select year,
round(((sales_volume - previous_sales_volume)/nullif(previous_sales_volume,0)) * 100, 2) as Sales_Value_Growth
from T2