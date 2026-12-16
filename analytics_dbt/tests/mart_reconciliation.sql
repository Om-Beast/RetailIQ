with expected as (
    select order_date, channel_id, count(*) as lines,
        sum(net_revenue_paise) as revenue, sum(contribution_paise) as contribution,
        sum(fulfilled_qty) as shipped, sum(returned_qty) as returned,
        count(distinct case when fulfilled_qty > 0 then order_id end) as orders
    from {{ ref('stg_sales') }}
    group by order_date, channel_id
)
select e.order_date, e.channel_id
from expected e
full outer join {{ ref('mart_daily_channel') }} m
    on e.order_date = m.order_date and e.channel_id = m.channel_id
where e.order_date is null or m.order_date is null
   or e.lines <> m.attempted_lines or e.revenue <> m.net_revenue_paise
   or e.contribution <> m.contribution_paise or e.shipped <> m.shipped_units
   or e.returned <> m.returned_units or e.orders <> m.fulfilled_orders
