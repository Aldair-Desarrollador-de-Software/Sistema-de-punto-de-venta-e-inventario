from __future__ import annotations

from collections import defaultdict

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..database import get_db
from ..deps import current_user
from ..models import Product, Sale, SaleItem, User
from ..schemas import SaleIn, SaleItemOut, SaleOut

router = APIRouter(prefix="/sales", tags=["sales"])


def to_out(sale: Sale) -> SaleOut:
    return SaleOut(
        id=sale.id,
        created_at=sale.created_at,
        cashier=sale.cashier.username,
        payment_method=sale.payment_method,
        total_cents=sale.total_cents,
        items=[
            SaleItemOut(
                product_id=i.product_id,
                name=i.product.name,
                quantity=i.quantity,
                unit_price_cents=i.unit_price_cents,
            )
            for i in sale.items
        ],
    )


@router.post("", response_model=SaleOut, status_code=status.HTTP_201_CREATED)
def create_sale(payload: SaleIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    """Registra una venta de forma atómica: valida stock, descuenta inventario y guarda el ticket
    en una sola transacción. Si algo falla, no se descuenta nada."""
    wanted: dict[int, int] = defaultdict(int)
    for item in payload.items:  # une líneas repetidas del mismo producto
        wanted[item.product_id] += item.quantity

    products = {
        p.id: p
        for p in db.scalars(
            select(Product).where(Product.id.in_(wanted), Product.active.is_(True))
        )
    }
    missing = sorted(set(wanted) - set(products))
    if missing:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Productos inexistentes: {missing}")

    short = [p.name for p in products.values() if p.stock < wanted[p.id]]
    if short:
        raise HTTPException(
            status.HTTP_409_CONFLICT, f"Stock insuficiente: {', '.join(sorted(short))}"
        )

    sale = Sale(cashier_id=user.id, payment_method=payload.payment_method)
    total = 0
    for pid, qty in wanted.items():
        product = products[pid]
        product.stock -= qty
        total += qty * product.price_cents
        sale.items.append(
            SaleItem(
                product_id=pid,
                quantity=qty,
                unit_price_cents=product.price_cents,
                unit_cost_cents=product.cost_cents,
            )
        )
    sale.total_cents = total
    db.add(sale)
    db.commit()
    db.refresh(sale)
    return to_out(sale)


@router.get("", response_model=list[SaleOut])
def list_sales(
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
):
    stmt = (
        select(Sale)
        .options(selectinload(Sale.items).selectinload(SaleItem.product), selectinload(Sale.cashier))
        .order_by(Sale.created_at.desc())
        .limit(limit)
    )
    if user.role != "admin":  # el cajero solo ve sus propias ventas
        stmt = stmt.where(Sale.cashier_id == user.id)
    return [to_out(s) for s in db.scalars(stmt)]
