select * from {{ ref('customers') }}
where arm is null or visit is null or conversion is null or spend_cents is null
    or visit not in (0, 1) or conversion not in (0, 1) or spend_cents < 0
    or conversion > visit or (spend_cents > 0 and conversion = 0)
