# Mechanic Shop API

A Flask REST API for a mechanic shop, built with the Application Factory Pattern, Flask-SQLAlchemy, and Flask-Marshmallow. Manages `customers`, `mechanics`, and `service_tickets`, including a many-to-many relationship between service tickets and the mechanics assigned to them.

## Project Structure

```
app/
  __init__.py          # create_app() application factory, blueprint registration
  extensions.py         # db, ma singleton instances
  models.py              # Customer, Mechanic, ServiceTicket SQLAlchemy models
  blueprints/
    customer/
      __init__.py       # Blueprint init
      routes.py          # CRUD routes
      schemas.py          # Marshmallow schemas
    mechanic/
      __init__.py
      routes.py
      schemas.py
    service_ticket/
      __init__.py
      routes.py
      schemas.py
config.py                 # Config classes (dev/testing), DB URI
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

## Endpoints

### Customers (`/customers`)
| Method | Route | Description |
|---|---|---|
| POST | `/customers/` | Create a customer |
| GET | `/customers/` | Get all customers |
| GET | `/customers/<id>` | Get a single customer |
| PUT | `/customers/<id>` | Update a customer |
| DELETE | `/customers/<id>` | Delete a customer |

### Mechanics (`/mechanics`)
| Method | Route | Description |
|---|---|---|
| POST | `/mechanics/` | Create a mechanic |
| GET | `/mechanics/` | Get all mechanics |
| PUT | `/mechanics/<id>` | Update a mechanic |
| DELETE | `/mechanics/<id>` | Delete a mechanic |

### Service Tickets (`/service-tickets`)
| Method | Route | Description |
|---|---|---|
| POST | `/service-tickets/` | Create a service ticket |
| GET | `/service-tickets/` | Get all service tickets |
| PUT | `/service-tickets/<ticket_id>/assign-mechanic/<mechanic_id>` | Assign a mechanic to a ticket |
| PUT | `/service-tickets/<ticket_id>/remove-mechanic/<mechanic_id>` | Remove a mechanic from a ticket |

## Sample Request Bodies

**Create customer**
```json
{ "name": "Alice", "email": "alice@example.com", "phone": "555-1234" }
```

**Create mechanic**
```json
{ "name": "Bob", "email": "bob@example.com", "phone": "555-5678", "salary": 55000 }
```

**Create service ticket**
```json
{ "vin": "1HGCM82633A004352", "service_date": "2026-07-28", "service_desc": "Oil change", "customer_id": 1 }
```

## Testing with Postman

Import `postman_collection.json` into Postman (File > Import) to get a ready-made collection covering every endpoint above, including the assign/remove-mechanic flow. A collection variable `base_url` (default `http://127.0.0.1:5000`) controls the target host.
