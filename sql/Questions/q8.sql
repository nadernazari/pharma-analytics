-- 8. Sales Value / Volume per Category (ATC Level 1) Aggregate total sales value and volume per ATC L1 
--    category for 1401 and 1402. (ATC example: B05XA03 → L1 = B = Blood & Blood Forming Organs)
;with T AS(
select dp.product_key, coalesce(upper(left(dp.atc_code, 1)),'Unknown') ATC_Level1
from dim_product dp)
select fps.year, T.ATC_Level1, SUM(fps.sales_value ) sales_value, SUM(fps.sales_volume ) sales_volume
from fact_pharma_sales fps 
inner join T on fps.product_key = T.product_key 
group by fps.year, T.ATC_Level1 
order by ATC_Level1, fps.year 
