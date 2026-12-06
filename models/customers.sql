select
    case segment when 'No E-Mail' then 'Control'
        when 'Mens E-Mail' then 'Mens'
        when 'Womens E-Mail' then 'Womens' end as arm,
    case when zip_code = 'Surburban' then 'Suburban' else zip_code end as geography,
    channel,
    recency,
    newbie,
    visit,
    conversion,
    cast(round(spend * 100) as {{ dbt.type_bigint() }}) as spend_cents
from {{ ref('hillstrom') }}
