-- 10. Sales Value / Volume per OTC Status If the dataset contains an OTC flag, analyze total sales for OTC vs. 
--     Rx (prescription) products. If not available, explain how you would identify or approximate OTC products.
select dp."OTC", fps.year, SUM(fps.sales_value)sales_value, SUM(fps.sales_volume ) sales_volume
from fact_pharma_sales fps 
inner join dim_product dp on fps.product_key = dp.product_key 
group by dp."OTC",fps.year
