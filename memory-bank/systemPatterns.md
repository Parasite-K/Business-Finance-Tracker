# System Patterns

## Architecture Overview
The project follows a modular structure to separate concerns:
- **Storage Layer (`storage.py`)**: Centralizes all SQL queries and database connection management. It provides abstraction for fetching, saving, updating, and deleting entities (clients, projects, transactions).
- **Reporting Logic (`reports.py`)**: Contains specific logic for aggregating transaction data into meaningful financial summaries (monthly, yearly, etc.).
- **API Layer (`api.py` & `routers/`)**: Uses FastAPI to expose endpoints. Each module has a corresponding router.
- **Data Validation**: Utilizes consistent naming and validation rules across the application.

## Database Strategy
- Use of `psycopg3` with `row_factory=dict_row` for easier data manipulation.
- Implementation of database constraints (e.g., checking transaction types and positive amounts).
- Separation of concerns ensures that changes to the DB schema or reporting logic don't require major overhauls of the API layer.
