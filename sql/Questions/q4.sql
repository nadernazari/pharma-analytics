-- 4. Sales Value per Supplier (Top 10, Year 1402) Identify the top 10 suppliers by sales value in 1402. 
--    Show their sales value change compared to 1401. If a supplier existed only in 1402 and not in 1401, 
--    treat its 1401 value as zero.
;with T1 as (
select fps.supplier_key , SUM(fps.sales_value) sales_value
from fact_pharma_sales fps 
where year = 1402
group by fps.supplier_key 
order by sales_value desc
limit 10),
T2 as (
select ds.supplier_name, 
sum(case when year = 1401 then fps.sales_value else 0 end) sales_value1401,
sum(case when year = 1402 then fps.sales_value else 0 end) sales_value1402
from fact_pharma_sales fps 
inner join dim_supplier ds on fps.supplier_key = ds.supplier_key
inner join T1 on T1.supplier_key = fps.supplier_key 
group by ds.supplier_name)
select supplier_name, sales_value1401, sales_value1402,
round(((sales_value1402 - sales_value1401) / nullif(sales_value1401,0)) * 100, 2) as Sales_Value_Growth 
from T2
order by sales_value1402 desc
