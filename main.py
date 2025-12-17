import math
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String, Numeric, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel

# --- НАСТРОЙКИ ---
DATABASE_URL = "postgresql://postgres:Storm_shadow2006@localhost:5432/FurnitureProject"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# --- МОДЕЛИ БД ---
class Product(Base):
    __tablename__ = "product"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    articlenumber = Column(Integer)
    min_cost = Column(Numeric)

class ProductWorkshop(Base):
    __tablename__ = "productworkshop"
    productid = Column(Integer, ForeignKey("product.id"), primary_key=True)
    workshop_id = Column(Integer, primary_key=True, default=1)
    productiontime = Column(Numeric)

# --- СХЕМЫ ---
class ProductSchema(BaseModel):
    title: str
    articlenumber: int
    min_cost: float
    production_time: float

# --- ПРИЛОЖЕНИЕ ---
app = FastAPI()

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

@app.get("/products")
def get_products(db: Session = Depends(get_db)):
    products = db.query(Product).all()
    result = []
    for p in products:
        times = db.query(ProductWorkshop.productiontime).filter(ProductWorkshop.productid == p.id).all()
        total_time = math.ceil(sum([float(t[0]) for t in times if t[0] is not None]))
        result.append({
            "id": p.id,
            "title": p.title,
            "article_number": p.articlenumber or 0,
            "total_production_time": total_time,
            "min_cost": float(p.min_cost or 0)
        })
    return result

@app.post("/products")
def create_product(data: ProductSchema, db: Session = Depends(get_db)):
    try:
        new_p = Product(title=data.title, articlenumber=data.articlenumber, min_cost=data.min_cost)
        db.add(new_p)
        db.flush()
        new_t = ProductWorkshop(productid=new_p.id, workshop_id=1, productiontime=data.production_time)
        db.add(new_t)
        db.commit()
        return {"status": "created", "id": new_p.id}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/products/{product_id}")
def update_product(product_id: int, data: ProductSchema, db: Session = Depends(get_db)):
    try:
        p = db.query(Product).filter(Product.id == product_id).first()
        if not p: raise HTTPException(status_code=404, detail="Not found")
        p.title, p.articlenumber, p.min_cost = data.title, data.articlenumber, data.min_cost
        t = db.query(ProductWorkshop).filter(ProductWorkshop.productid == product_id).first()
        if t: t.productiontime = data.production_time
        else: db.add(ProductWorkshop(productid=product_id, workshop_id=1, productiontime=data.production_time))
        db.commit()
        return {"status": "updated"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))