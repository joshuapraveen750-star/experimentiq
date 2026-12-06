with grouped as (
    select channel, arm, count(*) as customers,
        avg(1.0 * conversion) as conversion_rate
    from {{ ref('customers') }}
    group by channel, arm
)
select *,
    100.0 * (conversion_rate - max(case when arm = 'Control'
        then conversion_rate end) over (partition by channel)) as lift_pp
from grouped
