select
    line_id, order_id, cast(order_date as date) as order_date,
    channel_id, status, fulfilled_qty, returned_qty,
    gross_sales_paise, discount_paise, refund_paise,
    net_revenue_paise, cogs_paise, gross_profit_paise,
    channel_fee_paise, shipping_paise, return_cost_paise, contribution_paise
from {{ ref('raw_sales') }}
