# The POST search, in five pieces (paste them in this order)

| Stop | File here | Where it goes in your catalog |
|---|---|---|
| 1. The door | `search.py` | a new file `app/routers/search.py` |
| 2. The form | `schemas_search.py` | a new file `app/schemas/search.py` |
| 3. The service | `search_service.py` | a new file `app/services/search_service.py` |
| 4. The query | `product_repository-add-this-method.txt` | inside the class in `app/repositories/product_repository.py`, above `async def add`. Also change the first lines of that file to `from decimal import Decimal`, `from sqlalchemy import func, or_, select` and `from app.db.models import Product, State` |
| 5. The plug | `main-add-these-lines.txt` | `app/main.py` |

The editor shows red marks until the last piece is in. That is normal.
