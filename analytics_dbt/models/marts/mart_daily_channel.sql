-- Grain: one row per order date and channel. All money in INR paise.
with aggregated as (
    select
        s.order_date, s.channel_id, c.channel,
        count(*) as attempted_lines,
        count(distinct case when s.fulfilled_qty > 0 then s.order_id end) as fulfilled_orders,
        sum(s.fulfilled_qty) as shipped_units,
        sum(s.returned_qty) as returned_units,
        sum(s.net_revenue_paise) as net_revenue_paise,
        sum(s.contribution_paise) as contribution_paise
    from {{ ref('stg_sales') }} s
    left join {{ ref('stg_channels') }} c on s.channel_id = c.channel_id
    group by s.order_date, s.channel_id, c.channel
)
select *,
    1.0 * net_revenue_paise / nullif(fulfilled_orders, 0) as aov_paise,
    1.0 * contribution_paise / nullif(net_revenue_paise, 0) as contribution_margin,
    1.0 * returned_units / nullif(shipped_units, 0) as unit_return_rate
from aggregated
