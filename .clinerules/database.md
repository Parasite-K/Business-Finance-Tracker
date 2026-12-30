# Database & Schema Rules

## Data Access Layer
- All direct database interactions should go through the functions defined in `storage.py`.
- Do not write raw SQL directly in `api.py` or `reports.py`; use the existing abstraction layer.

## Schema Awareness
- Refer to `schema.sql` for table definitions and constraints.
- Ensure any new fields are added via migrations (if applicable) or updated in both `schema.sql` and the relevant storage functions.
- Respect foreign key constraints between `clients`, `projects`, and `transactions`.
