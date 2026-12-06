with grouped as (
    select arm, count(*) as customers, sum(visit) as visits,
        sum(conversion) as conversions, sum(spend_cents) as revenue_cents,
        avg(1.0 * conversion) as conversion_rate
    from {{ ref('customers') }}
    group by arm
)
select *,
    100.0 * (conversion_rate - max(case when arm = 'Control'
        then conversion_rate end) over ()) as lift_pp
from grouped
