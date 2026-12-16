select line_id
from {{ ref('stg_sales') }}
where fulfilled_qty is null or returned_qty is null
   or fulfilled_qty < 0 or returned_qty < 0 or returned_qty > fulfilled_qty
