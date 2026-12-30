# General Project Rules - Business Finance Tracker

## Core Principles
- **Code Integrity**: Do not ref40ter or modify existing application functionality unless explicitly requested and scoped. Preserve the current coding structure, naming conventions, and patterns.
- **Fact-Based Development**: Rely on the `memory-bank/` to understand context before starting significant tasks.
- **Security**: Never read, copy, or expose secrets from `.env` files or other environment configuration files.

## Navigation & Discovery
- **Exclusions**: Ignore `.venv`, `__pycache__`, and other generated build artifacts during routine scans.
- **Memory Bank Workflow**: 
    1. Read `memory-bank/activeContext.md` and `memory-bank/progress.md` before starting any task.
    2. Update `memory-bank/progress.md` as tasks are completed or milestones reached.
    3. Update `memory-bank/techContext.md` and `memory-bank/systemPatterns.md` after significant changes to architecture or logic.

## Development Workflow
- Always refer to the existing code in `storage.py` for database interactions.
- Use standard Python practices and adhere to the conventions established in `requirements.txt`.
