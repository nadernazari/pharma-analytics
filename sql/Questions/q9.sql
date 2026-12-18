-- 9. Percent Stack Sales Value / Volume by ATC Category Display a stacked percentage view showing 
--    the contribution of each ATC L1 category to total sales value and volume for both years.
;with T1 AS(
select dp.product_key, coalesce(Upper(left(dp.atc_code, 1)),'Unknown') ATC_Level1
from dim_product dp),
T2 as(
select year,SUM(fps.sales_value ) sales_value, SUM(fps.sales_volume ) sales_volume
from fact_pharma_sales fps
group by year)
select fps.year, T1.ATC_Level1, 
SUM(fps.sales_value) sales_value, 
SUM(fps.sales_volume) sales_volume,
(SUM(fps.sales_value) / max(T2.sales_value)) * 100 sales_value_percentage,
(SUM(fps.sales_volume) / max(T2.sales_volume)) * 100 sales_volume_percentage
from fact_pharma_sales fps 
inner join T1 on fps.product_key = T1.product_key 
inner join T2 on fps.year = T2.year 
group by fps.year, T1.ATC_Level1