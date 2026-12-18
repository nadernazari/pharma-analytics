-- 1.Sales Volume / Sales Value per Year Compare overall sales volume and sales value for 1401 and 1402.
;with T1 as (
select fps."year", sum(fps.sales_value ) Sales_value, sum(fps.sales_volume ) Sales_volume
from fact_pharma_sales fps 
group by fps."year"), 
T2 AS(
select 
year,Sales_value,Sales_volume,
lag(Sales_value) over (order by year) previous_sales_value,
lag(sales_volume) over (order by year) previous_sales_volume
from T1)
select year, Sales_value, Sales_volume,
round(((Sales_value - previous_sales_value)/nullif(previous_sales_value,0)) * 100, 2) as Sales_Value_Growth,
round(((sales_volume - previous_sales_volume)/nullif(previous_sales_volume,0)) * 100, 2) as Sales_Volume_Growth  
from T2