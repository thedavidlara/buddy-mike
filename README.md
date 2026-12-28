# Buddy Mike

A voice-driven grocery inventory system made up of a backend, an app and a small custom circuit board.

## Status
Phase one: the backend works. The app, voice input, and hardware have not been started yet.

## What works now
A REST API built with FastAPI and SQLite (Python) that can:

- list everything in an inventory
- add an item with a name, quantity, and location
- use up some of an item, removing it when none are left
- restock an item
- discard an item completely

Requests are validated so blank names, quantities less than 1, and unknown items are rejected. Data is kept in a SQLite file, so it survives restarts.

## How to Run it
You need Python 3.10 or newer and Git.

```
git clone https://github.com/thedavidlara/buddy-mike.git
cd buddy-mike
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-dev.txt
pytest
fastapi dev main.py
```

Then open http://127.0.0.1:8000/docs to try every request in your browser.

## API
| Request | What it does |
| --- | --- |
| `GET /items` | List all items |
| `POST /items` | Add an item (`name`, `quantity`, `location`) |
| `POST /items/{id}/use?amount=1` | Use up some of an item |
| `POST /items/{id}/restock?amount=1` | Add more of an item |
| `DELETE /items/{id}` | Discard an item |

## Roadmap
- **Households and users**: Each household has users, and each user has their own inventory. The same item can exist in more than one inventory (e.g. Mike has one brand of milk while his lactose intolerant partner has a lactose-free brand of milk) and household members can view the inventories of other household members.
- **Look up by name**: Turn a spoken name like "milk" into the right item, and inquire whose inventory if multiple instances exist.
- **Voice input**: Speak to add, use and discard items.
- **Custom PCB**: A small fridge-magnet device that takes voice input.
- **Mobile app**: For browsing the inventory when grocery shopping.
- **Brand specificity**: For whenever someone forgets a specific brand they or a household member prefer.