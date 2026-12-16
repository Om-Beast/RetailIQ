select line_id
from {{ ref('stg_sales') }}
where gross_sales_paise is null or discount_paise is null or refund_paise is null
   or cogs_paise is null or gross_profit_paise is null or channel_fee_paise is null
   or shipping_paise is null or return_cost_paise is null
   or net_revenue_paise <> gross_sales_paise - discount_paise - refund_paise
   or gross_profit_paise <> net_revenue_paise - cogs_paise
   or contribution_paise <> gross_profit_paise - channel_fee_paise - shipping_paise - return_cost_paise
