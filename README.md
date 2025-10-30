### Project structure

```everstox_connector/
│
├── main.py           → Entry point: order fetching, filtering & transformation
├── client.py         → GraphQL client handling API calls, throttling & retries (httpx-based)
├── query.py          → Shopify GraphQL query definitions
├── mutation.py       → Placeholder for future Everstox POST logic
├── transform.py      → Maps Shopify data → Everstox payload schema
├── .env              → Environment variables (Shopify URL & Token)
└── README.md         → Documentation
└── AI_NOTES.md       → Documentation
```

| Module           | Responsibility                         | Key Highlights                                                                                           |
| ---------------- | -------------------------------------- | -------------------------------------------------------------------------------------------------------- |
| **client.py**    | Handles Shopify GraphQL communication  | Uses **httpx** (for async-ready support), includes throttling backoff, retry logic, and cost monitoring. |
| **query.py**     | Defines reusable GraphQL queries       | Filters for **last 14 days**, **paid**, and **unfulfilled** orders.                                      |
| **mutation.py**  | Simulates Everstox POST payload        | Builds dry-run HTTP request body.                                                                        |
| **transform.py** | Converts Shopify order → Everstox JSON | Fills missing data with placeholders, normalizes price & tax fields.                                     |
| **main.py**      | Core workflow controller               | Fetch → Filter → Transform → Dry-run POST → Log results with exception handling.                         |

### Setup & Installation
```commandline
git clone https://github.com/<your-username>/everstox-shopify-connector.git
cd everstox-shopify-connector
```

```commandline
python3 -m venv venv
source venv/bin/activate
```

```commandline
pip install -r requirements.txt
```

```
python main.py
```

### Development Approach
Step 1: Folder Structure Setup
Started by defining a modular structure to separate concerns — client, queries, mutations, transformations, etc. This makes the project extensible for future async or REST additions.

Step 2: Client Implementation
The GraphQLClient was built using httpx instead of requests to allow easy transition to asynchronous execution in the future.
This ensures the end user doesn’t have to wait while data is fetched and processed.
The client includes:
Automatic retry and exponential backoff for throttling (HTTP 429).
Logging for cost metrics (requestedQueryCost, throttleStatus).
Configurable via .env for secure token storage.

Step 3: Query Definition
The query.py file defines a GraphQL schema using graphene and a reusable query to fetch:
Orders from the last 14 days.
Orders that are paid and not yet fulfilled.
The query was iteratively refined to match Shopify’s filtering syntax.

Step 4: Main Logic
main.py was implemented with proper logging, try/except blocks, and error-safe data access.
It orchestrates the workflow — fetching, filtering, transforming, and logging the results.
Type hinting can be improved further after endpoint testing, especially in transformation and client responses, for more robust static analysis.

Step 5: Enhancements
The rate limiting and costs optimization have been acheieved by using the metadata of the endpoints which are being accessed
and then used for more robust solutions.

### What could have been better:
1. Error handling and logging by testing
2. Defining proper type hints for each and every stage
3. Rate limiting and infrastrucutre could have been implemented better