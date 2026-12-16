select channel_id, channel
from {{ ref('raw_channels') }}
