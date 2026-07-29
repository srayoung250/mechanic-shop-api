# Mechanic Shop API

A Flask REST API for a mechanic shop, built with the Application Factory Pattern, Flask-SQLAlchemy, and Flask-Marshmallow. Manages `customers`, `mechanics`, `service_tickets`, and `inventory` (parts), with JWT authentication, rate limiting, and caching.

## Project Structure

```
app/
  __init__.py          # create_app() application factory, blueprint registration
  extensions.py        # db, ma, limiter, cache singleton instances
  models.py             # Customer, Mechanic, ServiceTicket, Inventory, TicketInventory
  utils.py               # JWT encode/decode helpers, token_required / mechanic_token_required decorators
  blueprints/
    customer/
      __init__.py       # Blueprint init
      routes.py          # CRUD + login + my-tickets
      schemas.py          # Marshmallow schemas (CustomerSchema, login_schema)
    mechanic/
      __init__.py
      routes.py            # CRUD + login + most-tickets ranking
      schemas.py
    service_ticket/
      __init__.py
      routes.py            # CRUD + assign/remove/edit mechanics + add-part
      schemas.py
    inventory/
      __init__.py
      routes.py            # CRUD for parts
      schemas.py
config.py                 # Config classes (dev/testing), DB URI, cache/rate-limit config
run.py                      # Entry point
requirements.txt
postman_collection.json     # Importable Postman collection for all endpoints
```

## Setup

1. Clone the repo and enter the project folder.
2. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Run the app (this also creates the SQLite database file on first run):

   ```bash
   python run.py
   ```

   The API will be available at `http://127.0.0.1:5000`.

By default the app uses a local SQLite database (`mechanic_shop.db`). To point at a different database (e.g. MySQL), set the `DATABASE_URI` environment variable before running.

## Authentication

Customers and mechanics each have their own login route and their own JWT token type (a `role` claim of `customer` or `mechanic` baked into the token). Tokens are valid for 24 hours.

- `POST /customers/login` — body `{ "email": ..., "password": ... }` → `{ "token": "...", "customer_id": ... }`
- `POST /mechanics/login` — body `{ "email": ..., "password": ... }` → `{ "token": "...", "mechanic_id": ... }`

Send the token on protected routes as `Authorization: Bearer <token>`.

- Routes wrapped in `@token_required` (customer token) inject `customer_id` as the first argument.
- Routes wrapped in `@mechanic_token_required` (mechanic token) inject `mechanic_id` as the first argument, and reject customer tokens (and vice versa).
- Customers may only update/delete their own account (`customer_id` from the token must match the `id` in the URL).

## Rate Limiting & Caching

- A default app-wide rate limit (`200 per day`, `50 per hour`) applies to every route via `Flask-Limiter`.
- `POST /customers/login` and `POST /mechanics/login` carry a tighter `10 per minute` limit to slow down credential guessing.
- `GET /inventory/` and `GET /mechanics/most-tickets` are cached for 60 seconds via `Flask-Caching`.

## Endpoints

### Customers (`/customers`)
| Method | Route | Auth | Description |
|---|---|---|---|
| POST | `/customers/` | — | Create a customer |
| POST | `/customers/login` | — | Log in, returns a JWT (rate limited) |
| GET | `/customers/my-tickets` | Customer token | Service tickets belonging to the logged-in customer |
| GET | `/customers/?page=&per_page=` | — | Get all customers (paginated) |
| GET | `/customers/<id>` | — | Get a single customer |
| PUT | `/customers/<id>` | Customer token (self) | Update a customer |
| DELETE | `/customers/<id>` | Customer token (self) | Delete a customer |

### Mechanics (`/mechanics`)
| Method | Route | Auth | Description |
|---|---|---|---|
| POST | `/mechanics/` | — | Create a mechanic |
| POST | `/mechanics/login` | — | Log in, returns a JWT (rate limited) |
| GET | `/mechanics/` | — | Get all mechanics |
| GET | `/mechanics/most-tickets` | — | Mechanics ranked by number of tickets worked (cached) |
| PUT | `/mechanics/<id>` | Mechanic token | Update a mechanic |
| DELETE | `/mechanics/<id>` | Mechanic token | Delete a mechanic |

### Service Tickets (`/service-tickets`)
| Method | Route | Auth | Description |
|---|---|---|---|
| POST | `/service-tickets/` | — | Create a service ticket |
| GET | `/service-tickets/` | — | Get all service tickets |
| PUT | `/service-tickets/<ticket_id>/assign-mechanic/<mechanic_id>` | Mechanic token | Assign a mechanic to a ticket |
| PUT | `/service-tickets/<ticket_id>/remove-mechanic/<mechanic_id>` | Mechanic token | Remove a mechanic from a ticket |
| PUT | `/service-tickets/<ticket_id>/edit` | Mechanic token | Bulk add/remove mechanics via `{"add_ids": [...], "remove_ids": [...]}` |
| POST | `/service-tickets/<ticket_id>/add-part` | Mechanic token | Add a part to a ticket via `{"inventory_id": ..., "quantity": ...}` |

### Inventory (`/inventory`)
| Method | Route | Auth | Description |
|---|---|---|---|
| POST | `/inventory/` | Mechanic token | Create a part |
| GET | `/inventory/` | — | Get all parts (cached) |
| GET | `/inventory/<id>` | — | Get a single part |
| PUT | `/inventory/<id>` | Mechanic token | Update a part |
| DELETE | `/inventory/<id>` | Mechanic token | Delete a part |

## Data Model

- `Customer` 1—N `ServiceTicket`
- `Mechanic` M—N `ServiceTicket` (via `service_mechanics` join table)
- `Inventory` (parts) M—N `ServiceTicket` (via the `TicketInventory` association model, which also carries a `quantity` column for how many of that part were used on the ticket)

## Sample Request Bodies

**Create customer**
```json
{ "name": "Alice", "email": "alice@example.com", "phone": "555-1234", "password": "secret123" }
```

**Customer login**
```json
{ "email": "alice@example.com", "password": "secret123" }
```

**Create mechanic**
```json
{ "name": "Bob", "email": "bob@example.com", "phone": "555-5678", "salary": 55000, "password": "mechpass" }
```

**Create service ticket**
```json
{ "vin": "1HGCM82633A004352", "service_date": "2026-07-28", "service_desc": "Oil change", "customer_id": 1 }
```

**Edit ticket mechanics**
```json
{ "add_ids": [2, 3], "remove_ids": [1] }
```

**Create inventory part**
```json
{ "name": "Oil Filter", "price": 9.99 }
```

**Add part to ticket**
```json
{ "inventory_id": 1, "quantity": 2 }
```

## Testing with Postman

Import `postman_collection.json` into Postman (File > Import) to get a ready-made collection covering every endpoint above. A collection variable `base_url` (default `http://127.0.0.1:5000`) controls the target host; `customer_token` and `mechanic_token` are auto-populated by the login requests' test scripts and reused by the protected requests.
