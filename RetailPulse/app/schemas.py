from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class LoginIn(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1, max_length=200)


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str
    role: str


class ProductIn(BaseModel):
    sku: str = Field(min_length=1, max_length=32)
    name: str = Field(min_length=1, max_length=120)
    category: str = Field(min_length=1, max_length=60)
    price_cents: int = Field(ge=0)
    cost_cents: int = Field(ge=0)
    stock: int = Field(ge=0)
    min_stock: int = Field(ge=0, default=5)


class ProductOut(ProductIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    active: bool


class SaleItemIn(BaseModel):
    product_id: int
    quantity: int = Field(gt=0, le=10_000)


class SaleIn(BaseModel):
    items: list[SaleItemIn] = Field(min_length=1)
    payment_method: Literal["efectivo", "tarjeta"] = "efectivo"


class SaleItemOut(BaseModel):
    product_id: int
    name: str
    quantity: int
    unit_price_cents: int


class SaleOut(BaseModel):
    id: int
    created_at: datetime
    cashier: str
    payment_method: str
    total_cents: int
    items: list[SaleItemOut]


class Summary(BaseModel):
    revenue_today_cents: int
    revenue_yesterday_cents: int
    profit_today_cents: int
    tickets_today: int
    units_today: int
    avg_ticket_cents: int
    revenue_month_cents: int
    low_stock_count: int


class DayPoint(BaseModel):
    day: str
    revenue_cents: int
    tickets: int


class RankPoint(BaseModel):
    name: str
    units: int
    revenue_cents: int
