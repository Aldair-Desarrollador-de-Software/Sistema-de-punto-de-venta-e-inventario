from __future__ import annotations

from datetime import date, datetime, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import admin_only
from ..models import Product, Sale, SaleItem
from ..schemas import DayPoint, RankPoint, Summary

router = APIRouter(prefix="/reports", tags=["reports"], dependencies=[Depends(admin_only)])


def _start(d: date) -> datetime:
    return datetime.combine(d, datetime.min.time())


def _revenue(db: Session, start: datetime, end: datetime) -> int:
    return db.scalar(
        select(func.coalesce(func.sum(Sale.total_cents), 0)).where(
            Sale.created_at >= start, Sale.created_at < end
        )
    )


@router.get("/summary", response_model=Summary)
def summary(db: Session = Depends(get_db)):
    today = date.today()
    t0, t1 = _start(today), _start(today + timedelta(days=1))
    y0 = _start(today - timedelta(days=1))
    m0 = _start(today.replace(day=1))

    tickets = db.scalar(
        select(func.count(Sale.id)).where(Sale.created_at >= t0, Sale.created_at < t1)
    )
    units, profit = db.execute(
        select(
            func.coalesce(func.sum(SaleItem.quantity), 0),
            func.coalesce(
                func.sum(SaleItem.quantity * (SaleItem.unit_price_cents - SaleItem.unit_cost_cents)), 0
            ),
        )
        .join(Sale)
        .where(Sale.created_at >= t0, Sale.created_at < t1)
    ).one()
    revenue = _revenue(db, t0, t1)
    low = db.scalar(
        select(func.count(Product.id)).where(
            Product.active.is_(True), Product.stock <= Product.min_stock
        )
    )
    return Summary(
        revenue_today_cents=revenue,
        revenue_yesterday_cents=_revenue(db, y0, t0),
        profit_today_cents=profit,
        tickets_today=tickets,
        units_today=units,
        avg_ticket_cents=revenue // tickets if tickets else 0,
        revenue_month_cents=_revenue(db, m0, t1),
        low_stock_count=low,
    )


@router.get("/sales-by-day", response_model=list[DayPoint])
def sales_by_day(days: int = Query(14, ge=1, le=90), db: Session = Depends(get_db)):
    first = date.today() - timedelta(days=days - 1)
    rows = db.execute(
        select(func.date(Sale.created_at), func.sum(Sale.total_cents), func.count(Sale.id))
        .where(Sale.created_at >= _start(first))
        .group_by(func.date(Sale.created_at))
    ).all()
    by_day = {r[0]: (int(r[1]), int(r[2])) for r in rows}
    out = []
    for i in range(days):  # rellena con ceros los días sin ventas
        d = (first + timedelta(days=i)).isoformat()
        revenue, count = by_day.get(d, (0, 0))
        out.append(DayPoint(day=d, revenue_cents=revenue, tickets=count))
    return out


def _ranking(db: Session, column, days: int, limit: int) -> list[RankPoint]:
    since = _start(date.today() - timedelta(days=days - 1))
    revenue = func.sum(SaleItem.quantity * SaleItem.unit_price_cents)
    rows = db.execute(
        select(column, func.sum(SaleItem.quantity), revenue)
        .join(Sale, Sale.id == SaleItem.sale_id)
        .join(Product, Product.id == SaleItem.product_id)
        .where(Sale.created_at >= since)
        .group_by(column)
        .order_by(revenue.desc())
        .limit(limit)
    ).all()
    return [RankPoint(name=r[0], units=int(r[1]), revenue_cents=int(r[2])) for r in rows]


@router.get("/top-products", response_model=list[RankPoint])
def top_products(days: int = Query(30, ge=1, le=365), limit: int = Query(5, ge=1, le=20),
                 db: Session = Depends(get_db)):
    return _ranking(db, Product.name, days, limit)


@router.get("/by-category", response_model=list[RankPoint])
def by_category(days: int = Query(30, ge=1, le=365), db: Session = Depends(get_db)):
    return _ranking(db, Product.category, days, 20)
