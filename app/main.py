from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

app = FastAPI(
    title="FastAPI AKS Demo",
    description="Demo API for FastAPI + Docker + AKS deployment",
    version="1.0.0"
)

# Data Models
class Item(BaseModel):
    id: Optional[int] = None
    name: str
    description: Optional[str] = None
    price: float
    created_at: Optional[datetime] = None

# In-memory storage (replace with database in production)
items_db: List[Item] = [
    Item(id=1, name="Laptop", description="Dell XPS 13", price=999.99, created_at=datetime.now()),
    Item(id=2, name="Mouse", description="Logitech MX Master", price=99.99, created_at=datetime.now()),
]

# Health check endpoint (required for Kubernetes)
@app.get("/health")
async def health_check():
    """Health check endpoint for Kubernetes liveness/readiness probes"""
    return {
        "status": "healthy",
        "service": "fastapi-aks-demo",
        "timestamp": datetime.now().isoformat()
    }

# Root endpoint
@app.get("/")
async def root():
    """Welcome endpoint"""
    return {
        "message": "Welcome to FastAPI + Docker + AKS Demo!",
        "docs": "/docs",
        "health": "/health"
    }

# Get all items
@app.get("/api/items", response_model=List[Item])
async def get_items():
    """Retrieve all items"""
    return items_db

# Get single item
@app.get("/api/items/{item_id}", response_model=Item)
async def get_item(item_id: int):
    """Retrieve a specific item by ID"""
    for item in items_db:
        if item.id == item_id:
            return item
    return {"error": "Item not found"}, 404

# Create new item
@app.post("/api/items", response_model=Item)
async def create_item(item: Item):
    """Create a new item"""
    # Auto-generate ID
    if items_db:
        item.id = max(i.id for i in items_db) + 1
    else:
        item.id = 1
    
    item.created_at = datetime.now()
    items_db.append(item)
    return item

# Update item
@app.put("/api/items/{item_id}", response_model=Item)
async def update_item(item_id: int, item_update: Item):
    """Update an existing item"""
    for i, item in enumerate(items_db):
        if item.id == item_id:
            item_update.id = item_id
            item_update.created_at = item.created_at
            items_db[i] = item_update
            return item_update
    return {"error": "Item not found"}, 404

# Delete item
@app.delete("/api/items/{item_id}")
async def delete_item(item_id: int):
    """Delete an item"""
    for i, item in enumerate(items_db):
        if item.id == item_id:
            deleted_item = items_db.pop(i)
            return {"message": "Item deleted", "deleted_item": deleted_item}
    return {"error": "Item not found"}, 404

# Get statistics
@app.get("/api/stats")
async def get_stats():
    """Get API statistics"""
    return {
        "total_items": len(items_db),
        "average_price": sum(item.price for item in items_db) / len(items_db) if items_db else 0,
        "max_price": max(item.price for item in items_db) if items_db else 0,
        "min_price": min(item.price for item in items_db) if items_db else 0,
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)