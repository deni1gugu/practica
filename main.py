import math
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String, Numeric, ForeignKey, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel

# --- НАСТРОЙКИ БАЗЫ ---
DATABASE_URL = "postgresql://postgres:Storm_shadow2006@localhost:5432/FurnitureProject"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# --- МОДЕЛИ ---
class Product(Base):
    __tablename__ = "product"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    articlenumber = Column(Integer)
    min_cost = Column(Numeric)

class ProductWorkshop(Base):
    __tablename__ = "productworkshop"
    productid = Column(Integer, ForeignKey("product.id"), primary_key=True)
    workshop_id = Column(Integer, primary_key=True)
    productiontime = Column(Numeric)
    people_count = Column(Integer)

# Схемы Pydantic (должны строго совпадать с тем, что шлет GUI)
class ProductSchema(BaseModel):
    title: str
    articlenumber: int
    min_cost: float
    production_time: float

class WorkshopSchema(BaseModel):
    workshop_id: int
    production_time: float
    people_count: int

app = FastAPI()

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

@app.get("/products")
def get_products(db: Session = Depends(get_db)):
    products = db.query(Product).all()
    res = []
    for p in products:
        times = db.query(ProductWorkshop.productiontime).filter(ProductWorkshop.productid == p.id).all()
        total = math.ceil(sum([float(t[0]) for t in times if t[0] is not None]))
        res.append({
            "id": p.id, 
            "title": p.title, 
            "article_number": p.articlenumber or 0, 
            "total_production_time": total, 
            "min_cost": float(p.min_cost or 0)
        })
    return res

@app.post("/products")
def create_product(data: ProductSchema, db: Session = Depends(get_db)):
    try:
        print(f"Получен запрос на добавление: {data.title}") # Отладка в консоль
        new_p = Product(title=data.title, articlenumber=data.articlenumber, min_cost=data.min_cost)
        db.add(new_p)
        db.flush() 
        
        # Сразу создаем запись в цехе, чтобы продукт был виден
        db.add(ProductWorkshop(productid=new_p.id, workshop_id=1, productiontime=data.production_time, people_count=1))
        db.commit()
        return {"status": "ok", "id": new_p.id}
    except Exception as e:
        db.rollback()
        print(f"Ошибка сервера: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/products/{product_id}/workshops")
def get_workshops(product_id: int, db: Session = Depends(get_db)):
    q = text('SELECT "workshop_id", "productiontime", "people_count" FROM "productworkshop" WHERE "productid" = :p_id')
    rows = db.execute(q, {"p_id": product_id}).fetchall()
    return [{"name": f"Цех №{r[0]}", "people": r[2] or 0, "time": float(r[1]) or 0.0} for r in rows]

@app.post("/products/{product_id}/workshops")
def add_workshop(product_id: int, data: WorkshopSchema, db: Session = Depends(get_db)):
    item = db.query(ProductWorkshop).filter(ProductWorkshop.productid == product_id, ProductWorkshop.workshop_id == data.workshop_id).first()
    if item:
        item.productiontime, item.people_count = data.production_time, data.people_count
    else:
        db.add(ProductWorkshop(productid=product_id, workshop_id=data.workshop_id, productiontime=data.production_time, people_count=data.people_count))
    db.commit()
    return {"status": "ok"}