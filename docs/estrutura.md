```md

my_project/
│
├── app/                          # Main application package
│   ├── __init__.py               # Makes it a Python package
│   │
│   ├── main.py                   # ⭐ ONLY: App creation, CORS, routers
│   │
│   ├── config.py                 # ⭐ ONLY: Configuration settings
│   │
│   ├── routers/                  # ⭐ ONLY: Route definitions (endpoints)
│   │   ├── __init__.py
│   │   ├── users.py              # All /users/* endpoints
│   │   ├── items.py              # All /items/* endpoints
│   │   └── health.py             # All /health/* endpoints
│   │
│   ├── schemas/                  # ⭐ ONLY: Pydantic models (Request/Response)
│   │   ├── __init__.py
│   │   ├── user.py               # User schemas
│   │   ├── item.py               # Item schemas
│   │   └── common.py             # Shared schemas
│   │
│   ├── services/                 # ⭐ ONLY: Business logic
│   │   ├── __init__.py
│   │   ├── user_service.py       # User business logic
│   │   └── item_service.py       # Item business logic
│   │
│   └── models/                   # ⭐ ONLY: Database models (if using DB)
│       ├── __init__.py
│       └── user.py
│
├── static/                       # Frontend files
│   ├── index.html
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
│
├── tests/                        # Tests
│   ├── __init__.py
│   ├── test_users.py
│   └── test_items.py
│
├── requirements.txt
├── run.py                        # Entry point
└── .env                          # Environment variables

```