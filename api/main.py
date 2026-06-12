from fastapi import FastAPI, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy.sql.expression import func
from typing import Optional
import models
import schemas

app = FastAPI(title="Quotes API", version="1.0.0")

models.Base.metadata.create_all(bind=models.engine)


def get_db():
    db = models.SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_or_create_tags(db: Session, tag_names: list[str]) -> list[models.Tag]:
    """Busca cada tag por nombre; si no existe, lo crea."""
    tags = []
    for name in tag_names:
        name = name.strip().lower()
        if not name:
            continue
        tag = db.query(models.Tag).filter(models.Tag.name == name).first()
        if not tag:
            tag = models.Tag(name=name)
            db.add(tag)
            db.flush()  # obtiene el ID sin hacer commit todavía
        tags.append(tag)
    return tags


@app.get("/")
def root():
    return {"message": "Quotes API funcionando ✅"}


@app.post("/quotes", response_model=schemas.QuoteOut, status_code=201)
def create_quote(quote: schemas.QuoteIn, db: Session = Depends(get_db)):
    db_quote = models.Quote(
        text=quote.text,
        author=quote.author,
        source_title=quote.source_title,
    )
    db_quote.tags = get_or_create_tags(db, quote.tags)
    db.add(db_quote)
    db.commit()
    db.refresh(db_quote)
    return db_quote


@app.get("/quotes", response_model=list[schemas.QuoteOut])
def list_quotes(
    q: Optional[str] = Query(None, description="Buscar en texto o autor"),
    author: Optional[str] = Query(None, description="Filtrar por autor"),
    tag: Optional[str] = Query(None, description="Filtrar por tag"),
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    query = db.query(models.Quote)

    if q:
        query = query.filter(
            models.Quote.text.ilike(f"%{q}%") | models.Quote.author.ilike(f"%{q}%")
        )
    if author:
        query = query.filter(models.Quote.author.ilike(f"%{author}%"))
    if tag:
        query = query.join(models.Quote.tags).filter(
            models.Tag.name == tag.strip().lower()
        )

    return query.order_by(models.Quote.created_at.desc()).offset(skip).limit(limit).all()


@app.get("/quotes/random", response_model=schemas.QuoteOut)
def random_quote(
    tag: Optional[str] = Query(None, description="Cita aleatoria de un tag específico"),
    db: Session = Depends(get_db),
):
    query = db.query(models.Quote)
    if tag:
        query = query.join(models.Quote.tags).filter(
            models.Tag.name == tag.strip().lower()
        )
    quote = query.order_by(func.random()).first()
    if not quote:
        raise HTTPException(status_code=404, detail="No hay citas para esos criterios")
    return quote


@app.get("/quotes/{quote_id}", response_model=schemas.QuoteOut)
def get_quote(quote_id: int, db: Session = Depends(get_db)):
    quote = db.query(models.Quote).filter(models.Quote.id == quote_id).first()
    if not quote:
        raise HTTPException(status_code=404, detail="Cita no encontrada")
    return quote


@app.put("/quotes/{quote_id}", response_model=schemas.QuoteOut)
def update_quote(quote_id: int, quote: schemas.QuoteIn, db: Session = Depends(get_db)):
    db_quote = db.query(models.Quote).filter(models.Quote.id == quote_id).first()
    if not db_quote:
        raise HTTPException(status_code=404, detail="Cita no encontrada")
    db_quote.text = quote.text
    db_quote.author = quote.author
    db_quote.source_title = quote.source_title
    db_quote.tags = get_or_create_tags(db, quote.tags)
    db.commit()
    db.refresh(db_quote)
    return db_quote


@app.delete("/quotes/{quote_id}", status_code=204)
def delete_quote(quote_id: int, db: Session = Depends(get_db)):
    db_quote = db.query(models.Quote).filter(models.Quote.id == quote_id).first()
    if not db_quote:
        raise HTTPException(status_code=404, detail="Cita no encontrada")
    db.delete(db_quote)
    db.commit()


@app.get("/tags", response_model=list[schemas.TagOut])
def list_tags(db: Session = Depends(get_db)):
    """Lista todos los tags existentes."""
    return db.query(models.Tag).order_by(models.Tag.name).all()


@app.get("/quotes/by-tag/{tag_name}", response_model=list[schemas.QuoteOut])
def quotes_by_tag(tag_name: str, skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    """Todas las citas que tienen un tag específico."""
    tag = db.query(models.Tag).filter(models.Tag.name == tag_name.strip().lower()).first()
    if not tag:
        raise HTTPException(status_code=404, detail=f"Tag '{tag_name}' no encontrado")
    return (
        db.query(models.Quote)
        .join(models.Quote.tags)
        .filter(models.Tag.name == tag.name)
        .order_by(models.Quote.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


@app.get("/quotes/by-author/{author_name}", response_model=list[schemas.QuoteOut])
def quotes_by_author(author_name: str, skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    """Todas las citas de un autor específico."""
    quotes = (
        db.query(models.Quote)
        .filter(models.Quote.author.ilike(f"%{author_name}%"))
        .order_by(models.Quote.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    if not quotes:
        raise HTTPException(status_code=404, detail=f"No se encontraron citas de '{author_name}'")
    return quotes
