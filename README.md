# Django Signals to Service Layer Refactoring

This project demonstrates the transition from implicit Django `post_save` signals to an explicit, maintainable, and performant Service Layer pattern for managing orders and user aggregate statistics.

## Architectural Comparison

### Signal-Based Approach (Implicit)
In a signal-based architecture, saving an `Order` model triggers an implicit side-effect (`post_save`) to update `UserStats`.
- **Drawbacks**:
  - Hidden control flow ("spooky action at a distance").
  - Bulk operations like `QuerySet.update()` or `bulk_create()` bypass signals entirely, creating data inconsistencies.
  - Test isolation issues caused by global signal registration.
  - Sub-optimal performance ($N+1$ query problem during batch saves).

```
View / Controller -> Order.save() -> post_save Signal -> Receiver -> UserStats.save()
```

### Service Layer Approach (Explicit)
In the Service Layer architecture, business logic is explicitly encapsulated in atomic service functions (`orders.services.create_order`).
- **Advantages**:
  - Predictable, explicit execution flow.
  - Enforces transactional integrity via `transaction.atomic()`.
  - Easily testable without global side-effects.
  - High performance via batch operations (`bulk_create` + `F()` queries).

```
View / Controller -> OrderService.create_order() -> Order.create() + UserStats.update()
```

---

## Data Models

### `Order` (`orders/models.py`)
- `user`: ForeignKey to Django `User` (CASCADE, `related_name='orders'`).
- `total`: DecimalField (`max_digits=10`, `decimal_places=2`).
- `status`: CharField (`max_length=20`, `default='pending'`).

### `UserStats` (`orders/models.py`)
- `user`: OneToOneField to Django `User` (CASCADE, `related_name='stats'`).
- `total_spent`: DecimalField (`max_digits=12`, `decimal_places=2`, `default=0`).
- `order_count`: IntegerField (`default=0`).

---

## Setup & Running

### Environment Configuration
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

Required environment variables documented in `.env.example`:
- `SECRET_KEY`
- `DEBUG`
- `POSTGRES_DB`
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `DB_HOST`
- `DB_PORT`

### Docker Compose (Recommended)
To start the application and PostgreSQL database with health checks:
```bash
docker-compose up --build
```
Migrations will run automatically upon startup.

### Local Development
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

---

## Running Tests

Run the full Django unit test suite:
```bash
python manage.py test
```

### Test Coverage
- `orders/tests/test_signals.py`: Tests signal logic, proves `QuerySet.update()` signal bypass, and ensures clean test isolation using `post_save.disconnect` in `tearDown`.
- `orders/tests/test_services.py`: Verifies `orders.services.create_order` transactional behavior and verifies signal disconnection on direct `Order.objects.create()`.

---

## Performance Benchmarking

To measure performance difference between signal-based updates and optimized service-based bulk updates:

```bash
python manage.py benchmark_updates
```

### Example Output
```text
Signal approach time: 0.5157s
Optimized service time: 0.0232s
Speedup factor: 22.26x
```
