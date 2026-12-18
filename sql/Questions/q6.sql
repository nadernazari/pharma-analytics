-- 6. Sales Volume per Distributor (Top 10) Identify the top 10 distributors by sales volume in 1402, 
-- and show volume change compared to 1401.
;with T1 as (
select fps.distributor_key , SUM(fps.sales_volume) sales_volume
from fact_pharma_sales fps 
where year = 1402
group by fps.distributor_key 
order by sales_volume desc
limit 10),
T2 as (
select dd.distributor_name , 
sum(case when year = 1401 then fps.sales_volume else 0 end) sales_volume1401,
sum(case when year = 1402 then fps.sales_volume else 0 end) sales_volume1402
from fact_pharma_sales fps 
inner join dim_distributor dd on fps.distributor_key = dd.distributor_key
inner join T1 on T1.distributor_key = fps.distributor_key 
group by dd.distributor_name)
select distributor_name, sales_volume1401, sales_volume1402,
round(((sales_volume1402 - sales_volume1401) / nullif(sales_volume1401,0)) * 100, 2) as Sales_Volume_Growth 
from T2
order by sales_volume1402 desc
