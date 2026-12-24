import sqlite3

from fastapi import FastAPI, HTTPException, Path, Query
from pydantic import BaseModel, Field

DATABASE = "buddy_mike.db"

app = FastAPI(title="Buddy Mike")

class NewItem(BaseModel):
    name: str = Field(min_length=1)
    quantity: int = Field(default=1, ge=1)
    location: str = "fridge"

def run_sql(sql, values=()):
    """Run one database command and return any rows it produced."""
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    with connection:
        rows = [dict(row) for row in connection.execute(sql, values).fetchall()]
    connection.close()
    return rows

# Create the table the first time the program starts.
run_sql(
    """
    CREATE TABLE IF NOT EXISTS items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        quantity INTEGER NOT NULL,
        location TEXT NOT NULL
    )
    """
)

@app.get("/items")
def list_items():
    return run_sql("SELECT * FROM items ORDER BY name")

@app.post("/items", status_code=201)
def add_item(item: NewItem):
    rows = run_sql(
        "INSERT INTO items (name, quantity, location) VALUES (?, ?, ?) RETURNING *",
        (item.name, item.quantity, item.location),
    )
    return rows[0]

# @app.post("/items/{item_id}/use")
# def use_item(item_id: int):
#     """Use up one of an item. Remove it when none are left."""
#     rows = run_sql(
#         "UPDATE items SET quantity = quantity - 1 WHERE id = ? RETURNING *",
#         (item_id,),
#     )
#     if not rows:
#         raise HTTPException(status_code=404, detail="Item not found")
#     if rows[0]["quantity"] <= 0:
#         run_sql("DELETE FROM items WHERE id = ?", (item_id,))
#     return rows[0]

@app.post("/items/{item_id}/use")
def use_item_amount(item_id: int, amount: int = Query(default=1, ge=1)):
    """Use up a specified amount of an item. Remove it when none are left."""
    rows = run_sql(
        "UPDATE items SET quantity = MAX(quantity - ?, 0) WHERE id = ? RETURNING *",
        (amount, item_id),
    )
    if not rows:
        raise HTTPException(status_code=404, detail="Item not found")
    if rows[0]["quantity"] <= 0:
        run_sql("DELETE FROM items WHERE id = ?", (item_id,))
    return rows[0]

@app.post("/items/{item_id}/restock")
def restock_item(item_id: int, amount: int = Query(default=1, ge=1)):
    """Restock an item by increasing its quantity."""
    rows = run_sql(
        "UPDATE items SET quantity = quantity + ? WHERE id = ? RETURNING *",
        (amount, item_id),
    )
    if not rows:
        raise HTTPException(status_code=404, detail="Item not found")
    return rows[0]

@app.delete("/items/{item_id}")
def discard_item(item_id: int):
    """Throw an item away completely."""
    rows = run_sql("DELETE FROM items WHERE id = ? RETURNING *", (item_id,))
    if not rows:
        raise HTTPException(status_code=404, detail="Item not found")
    return rows[0]
