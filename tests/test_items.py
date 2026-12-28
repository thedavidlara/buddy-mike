def add_eggs(client, quantity: int):
    """Add eggs to the inventory and return the item"""
    response = client.post("/items", json={"name": "eggs", "quantity": quantity})
    assert response.status_code == 201
    return response.json()


def test_inventory_starts_empty(client):
    """The inventory should start out empty."""
    assert client.get("/items").json() == []


def test_add_item_then_list_it(client):
    """Add an item to the inventory and then list it"""
    item = add_eggs(client, 2)
    assert item["name"] == "eggs"
    assert item["quantity"] == 2
    assert item["location"] == "fridge"
    assert client.get("/items").json() == [item]

def test_add_and_list_different_items(client):
    """Add different items to the inventory and then list them"""
    item1 = add_eggs(client, 2)
    response = client.post("/items", json={"name": "milk", "quantity": 1})
    assert response.status_code == 201
    item2 = response.json()
    assert client.get("/items").json() == [item1, item2]

def test_use_one_by_default(client):
    """Use one item by default when no amount is specified"""
    item = add_eggs(client, 3)
    response = client.post(f"/items/{item['id']}/use")
    assert response.status_code == 200
    assert response.json()["quantity"] == 2

def test_use_item_with_specified_amount(client):
    """Use a specified amount of an item"""
    item = add_eggs(client, 5)
    response = client.post(f"/items/{item['id']}/use?amount=3")
    assert response.status_code == 200
    assert response.json()["quantity"] == 2

def test_delete_item_when_depleted(client):
    """When an item is used up, it should be deleted from the inventory"""
    item = add_eggs(client, 1)
    response = client.post(f"/items/{item['id']}/use")
    assert response.status_code == 200
    assert response.json()["quantity"] == 0
    assert client.get("/items").json() == []

def test_using_more_than_available(client):
    """Using more than the avaialable quantity should set the quantity to zero and delete the item"""
    item = add_eggs(client, 2)
    response = client.post(f"/items/{item['id']}/use?amount=5")
    assert response.status_code == 200
    assert response.json()["quantity"] == 0
    assert client.get("/items").json() == []

def test_restock_item_default(client):
    """Restock an item by increasing its quantity"""
    item = add_eggs(client, 2)
    response = client.post(f"/items/{item['id']}/restock")
    assert response.status_code == 200
    assert response.json()["quantity"] == 3

def test_restock_item_with_specified_amount(client):
    """Restock an item by increasing its quantity by a specified amount"""
    item = add_eggs(client, 2)
    response = client.post(f"/items/{item['id']}/restock?amount=5")
    assert response.status_code == 200
    assert response.json()["quantity"] == 7

def test_restock_with_zero_amount_is_rejected(client):
    """Restocking with a zero amount should be rejected"""
    item = add_eggs(client, 2)
    response = client.post(f"/items/{item['id']}/restock?amount=0")
    assert response.status_code == 422

def test_restock_with_negative_amount_is_rejected(client):
    """Restocking with a negative amount should be rejected"""
    item = add_eggs(client, 2)
    response = client.post(f"/items/{item['id']}/restock?amount=-5")
    assert response.status_code == 422

def test_blank_name_is_rejected(client):
    """Adding an item with a blank name should be rejected"""
    response = client.post("/items", json={"name": "", "quantity": 1})
    assert response.status_code == 422


def test_zero_quantity_is_rejected(client):
    """Adding an item with a zero quantity should be rejected"""
    response = client.post("/items", json={"name": "eggs", "quantity": 0})
    assert response.status_code == 422

def test_negative_quantity_is_rejected(client):
    """Adding an item with a negative quantity should be rejected"""
    response = client.post("/items", json={"name": "eggs", "quantity": -5})
    assert response.status_code == 422

def test_use_nonexistent_item(client):
    """Using a nonexistent item should return a 404 error"""
    response = client.post("/items/999/use")
    assert response.status_code == 404

def test_delete_item(client):
    """Deleting an item should remove it from the inventory"""
    item = add_eggs(client, 2)
    response = client.delete(f"/items/{item['id']}")
    assert response.status_code == 200
    assert client.get("/items").json() == []

def test_missing_item_gives_404(client):
    """Interacting with a missing item should return a 404 error"""
    assert client.post("/items/999/use").status_code == 404
    assert client.post("/items/999/restock").status_code == 404
    assert client.delete("/items/999").status_code == 404