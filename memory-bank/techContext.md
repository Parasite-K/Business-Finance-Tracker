# Technical Context

## Stack
- **Language**: Python 3.x
- **Database**: PostgreSQL (via `psycopg3`)
- **Web Framework**: FastAPI (planned for full deployment)
- **Environment Management**: `python-dotenv`
- **CLI/Display**: `rich`, `click`

## Data Models (Schema)
- `clients`: ID, Name, GSTIN, Address, Phone, Email.
- `projects`: ID, Name, ClientID, StartDate, EndDate, EstimatedRevenue.
- `transactions`: ID, Type (income/expense), Category, Description, Date, Amount, ProjectID.

## Key Libraries
- `psycopg`: For robust PostgreSQL interaction with `dict_row` support.
- `pydantic`: For data validation and schema definition.
- `python-dotenv`: For managing environment variables like database credentials.
