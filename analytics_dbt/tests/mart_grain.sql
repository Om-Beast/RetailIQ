select order_date, channel_id
from {{ ref('mart_daily_channel') }}
group by order_date, channel_id
having count(*) <> 1
