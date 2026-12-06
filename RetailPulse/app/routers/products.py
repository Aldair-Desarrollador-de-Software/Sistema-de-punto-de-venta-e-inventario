from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import admin_only, current_user
from ..models import Product
from ..schemas import ProductIn, ProductOut

router = APIRouter(prefix="/products", tags=["products"], dependencies=[Depends(current_user)])


def _get_or_404(db: Session, product_id: int) -> Product:
    product = db.get(Product, product_id)
    if product is None or not product.active:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Producto no encontrado")
    return product


@router.get("", response_model=list[ProductOut])
def list_products(
    q: str | None = Query(None, description="Busca por nombre o SKU"),
    category: str | None = None,
    db: Session = Depends(get_db),
):
    stmt = select(Product).where(Product.active.is_(True)).order_by(Product.name)
    if q:
        like = f"%{q}%"
        stmt = stmt.where(Product.name.ilike(like) | Product.sku.ilike(like))
    if category:
        stmt = stmt.where(Product.category == category)
    return db.scalars(stmt).all()


@router.get("/low-stock", response_model=list[ProductOut])
def low_stock(db: Session = Depends(get_db)):
    stmt = (
        select(Product)
        .where(Product.active.is_(True), Product.stock <= Product.min_stock)
        .order_by(Product.stock)
    )
    return db.scalars(stmt).all()


@router.post("", response_model=ProductOut, status_code=status.HTTP_201_CREATED,
             dependencies=[Depends(admin_only)])
def create_product(payload: ProductIn, db: Session = Depends(get_db)):
    product = Product(**payload.model_dump())
    db.add(product)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Ya existe un producto con ese SKU") from None
    return product


@router.put("/{product_id}", response_model=ProductOut, dependencies=[Depends(admin_only)])
def update_product(product_id: int, payload: ProductIn, db: Session = Depends(get_db)):
    product = _get_or_404(db, product_id)
    for field, value in payload.model_dump().items():
        setattr(product, field, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Ya existe un producto con ese SKU") from None
    return product


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT,
               dependencies=[Depends(admin_only)])
def delete_product(product_id: int, db: Session = Depends(get_db)):
    """Baja lógica: conserva el historial de ventas que referencia al producto."""
    _get_or_404(db, product_id).active = False
    db.commit()
