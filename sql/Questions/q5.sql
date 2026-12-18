-- 5. Sales Volume per Supplier (Top 10, same order as Question 4) For the same top 10 suppliers from Q4 
--    (ranked by value), show their sales volume and volume change from 1401 to 1402. Keep the supplier 
--    order identical to Q4.
;with T1 as (
select fps.supplier_key , SUM(fps.sales_value) sales_value
from fact_pharma_sales fps 
where year = 1402
group by fps.supplier_key 
order by sales_value desc
limit 10),
T2 as (
select ds.supplier_name, fps.supplier_key,
sum(case when year = 1401 then fps.sales_volume else 0 end) sales_volume1401,
sum(case when year = 1402 then fps.sales_volume else 0 end) sales_volume1402
from fact_pharma_sales fps 
inner join dim_supplier ds on fps.supplier_key = ds.supplier_key
inner join T1 on T1.supplier_key = fps.supplier_key 
group by ds.supplier_name, fps.supplier_key)
select supplier_name, sales_volume1401, sales_volume1402,
round(((sales_volume1402 - sales_volume1401) / nullif(sales_volume1401,0)) * 100, 2) as Sales_Volume_Growth 
from T2 inner join T1 on T1.supplier_key = T2.supplier_key 
order by T1.sales_value desc
