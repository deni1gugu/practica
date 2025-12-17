from fastapi import FastAPI, Depends
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, Numeric
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from typing import List
import math

# 1. Подключение базы данных
DATABASE_URL = "postgresql://postgres:Storm_shadow2006@localhost:5432/FurnitureProject"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 2. Модели (из Задания 1)
class Product(Base):
    __tablename__ = "product"
    id = Column(Integer, primary_key=True)
    title = Column(String)
    articlenumber = Column(Integer)

class ProductWorkshop(Base):
    __tablename__ = "productworkshop"
    productid = Column(Integer, ForeignKey("product.id"), primary_key=True)
    workshop_id = Column(Integer, primary_key=True)
    productiontime = Column(Numeric) # Время в конкретном цехе

# 3. АЛГОРИТМ РАСЧЕТА (Задание 2)
def calculate_total_production_time(product_id: int, db: Session) -> int:
    """Алгоритм: суммирует время во всех цехах и округляет вверх до целого."""
    times = db.query(ProductWorkshop.productiontime).filter(ProductWorkshop.productid == product_id).all()
    
    total_time = sum([float(t[0]) for t in times])
    
    # Результат должен быть целым неотрицательным числом
    return max(0, math.ceil(total_time))

# 4. REST API (FastAPI)
app = FastAPI(title="Furniture API")

@app.get("/products")
def get_products():
    db = SessionLocal()
    try:
        products = db.query(Product).all()
        result = []
        for p in products:
            # 1. Считаем время
            # Проверь, чтобы фильтр шел по p.id
            times = db.query(ProductWorkshop.productiontime).filter(
                ProductWorkshop.productid == p.id
            ).all()
            
            # 2. Логируем для проверки в консоли (увидишь в терминале)
            print(f"Товар ID {p.id}: найдено записей в цехах - {len(times)}")
            
            total_time = sum([float(t[0]) for t in times if t[0] is not None])
            
            result.append({
                "id": p.id,
                "title": p.title,
                "article_number": p.articlenumber,
                "total_production_time": math.ceil(total_time)
            })
        return result
    except Exception as e:
        print(f"Ошибка: {e}")
        return {"error": str(e)}
    finally:
        db.close()