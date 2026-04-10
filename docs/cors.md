###  Understanding CORS Deeply


```txt
┌─────────────────────────────────────────────────────────────────────┐
│                         WHAT IS CORS?                                │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  Browser Security Rule:                                              │
│  "JavaScript on website A cannot make requests to website B"        │
│                                                                     │
│  Example:                                                           │
│  ┌─────────────────┐         ┌─────────────────┐                   │
│  │   Frontend      │         │     Backend     │                   │
│  │ localhost:5500  │ ───X─── │ localhost:8000  │                   │
│  │   (Browser)     │ BLOCKED │     (API)       │                   │
│  └─────────────────┘         └─────────────────┘                   │
│                                                                     │
│  Solution: Backend says "I allow localhost:5500" via CORS          │
│                                                                     │
│  ┌─────────────────┐         ┌─────────────────┐                   │
│  │   Frontend      │         │     Backend     │                   │
│  │ localhost:5500  │ ───✓─── │ localhost:8000  │                   │
│  │   (Browser)     │ ALLOWED │  (CORS enabled) │                   │
│  └─────────────────┘         └─────────────────┘                   │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```


##### CORS Options Explained

```py
app.add_middleware(
    CORSMiddleware,
    
    # Which domains can access your API
    # ["*"] = allow everyone (DANGEROUS in production)
    # ["http://localhost:5500"] = only VS Code Live Server
    allow_origins=["http://localhost:5500", "http://localhost:3000"],
    
    # Allow sending cookies/authentication
    allow_credentials=True,
    
    # Which HTTP methods are allowed
    # ["*"] = all methods (GET, POST, PUT, DELETE, etc.)
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    
    # Which headers can be sent
    # ["*"] = all headers
    allow_headers=["*"],
)

```