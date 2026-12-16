SELECT c.customer_id, c.gender, c.senior_citizen, c.partner, c.dependents, c.tenure,
       s.phone_service, s.multiple_lines, s.internet_service, s.online_security,
       s.online_backup, s.device_protection, s.tech_support, s.streaming_tv,
       s.streaming_movies, k.contract_type, k.paperless_billing, k.payment_method,
       k.monthly_charges::float AS monthly_charges,
       k.total_charges::float   AS total_charges,
       k.churn
FROM customers c
JOIN services  s USING (customer_id)
JOIN contracts k USING (customer_id)
ORDER BY c.customer_id;
