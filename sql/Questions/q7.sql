-- 7. Sales Value per Distributor (Top 10 by Volume from Q6) Using the same distributors from Q6 (ranked by volume),
--    report their sales value and value change from 1401 to 1402.
;with T1 as (
select fps.distributor_key , SUM(fps.sales_volume) sales_volume
from fact_pharma_sales fps 
where year = 1402
group by fps.distributor_key 
order by sales_volume desc
limit 10),
T2 as (
select dd.distributor_name , dd.distributor_key,
sum(case when year = 1401 then fps.sales_value else 0 end) sales_value1401,
sum(case when year = 1402 then fps.sales_value else 0 end) sales_value1402
from fact_pharma_sales fps 
inner join dim_distributor dd on fps.distributor_key = dd.distributor_key
inner join T1 on T1.distributor_key = fps.distributor_key 
group by dd.distributor_name, dd.distributor_key)
select distributor_name, sales_value1401, sales_value1402,
round(((sales_value1402 - sales_value1401) / nullif(sales_value1401,0)) * 100, 2) as Sales_Value_Growth 
from T2 inner join T1 on T2.distributor_key = T1.distributor_key
order by T1.sales_volume desc
