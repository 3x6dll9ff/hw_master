from fastapi import FastAPI, Path, Query
from pydantic import BaseModel, Field

app = FastAPI(title="Mini Projekat 3 API", version="1.0.0")


class DiscountRequest(BaseModel):
    price: float = Field(..., gt=0, le=1_000_000, description="Product price (> 0)")
    discount_percent: float = Field(
        ..., ge=0, le=100, description="Discount percentage (0-100)"
    )
    is_vip: bool = Field(default=False, description="Whether the customer is VIP")


class DiscountResponse(BaseModel):
    original_price: float
    applied_discount_percent: float
    final_price: float


@app.get("/health")
def health_check() -> dict[str, str]:
    """Return service health status."""
    return {"status": "ok"}


@app.post("/calculate-discount", response_model=DiscountResponse)
def calculate_discount(payload: DiscountRequest) -> DiscountResponse:
    """Calculate final price after applying discount and optional VIP bonus."""
    total_discount = payload.discount_percent + (5.0 if payload.is_vip else 0.0)
    applied_discount = min(total_discount, 100.0)
    final_price = round(payload.price * (1.0 - applied_discount / 100.0), 2)
    return DiscountResponse(
        original_price=payload.price,
        applied_discount_percent=applied_discount,
        final_price=final_price,
    )


@app.get("/items/{item_id}")
def read_item(
    item_id: int = Path(..., ge=1, description="Item ID (>= 1)"),
    q: str | None = Query(default=None, max_length=50, description="Optional search query"),
) -> dict[str, int | str | None]:
    """Return item details by ID and optional query string."""
    return {"item_id": item_id, "query": q}
