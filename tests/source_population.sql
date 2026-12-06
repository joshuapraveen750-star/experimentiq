select count(*) as rows_loaded, count(distinct arm) as arms
from {{ ref('customers') }}
having count(*) <> 64000 or count(distinct arm) <> 3
