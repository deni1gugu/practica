-- СОЗДАНИЕ СТРУКТУРЫ
CREATE TABLE ProductType (
    ID SERIAL PRIMARY KEY,
    Title VARCHAR(100),
    Coefficient DECIMAL(10, 2)
);

CREATE TABLE MaterialType (
    ID SERIAL PRIMARY KEY,
    Title VARCHAR(100),
    DefectPercentage DECIMAL(10, 4)
);

CREATE TABLE Product (
    ID SERIAL PRIMARY KEY,
    Title VARCHAR(255),
    ArticleNumber INT UNIQUE,
    MinCostPartner DECIMAL(15, 2),
    ProductTypeID INT REFERENCES ProductType(ID),
    MaterialTypeID INT REFERENCES MaterialType(ID)
);

CREATE TABLE Workshop (
    ID SERIAL PRIMARY KEY,
    Title VARCHAR(255),
    WorkshopType VARCHAR(100),
    PersonnelCount INT
);

CREATE TABLE ProductWorkshop (
    ProductID INT REFERENCES Product(ID),
    WorkshopID INT REFERENCES Workshop(ID),
    ProductionTime DECIMAL(10, 2),
    PRIMARY KEY (ProductID, WorkshopID)
);

-- ЗАПОЛНЕНИЕ ДАННЫХ
INSERT INTO ProductType (Title, Coefficient) VALUES
('Гостиные', 3.5), ('Прихожие', 5.6), ('Мягкая мебель', 3), 
('Кровати', 4.7), ('Шкафы', 1.5), ('Комоды', 2.3);

INSERT INTO MaterialType (Title, DefectPercentage) VALUES
('Мебельный щит из массива дерева', 0.008), ('Ламинированное ДСП', 0.007), 
('Фанера', 0.0055), ('МДФ', 0.003);

INSERT INTO Workshop (Title, WorkshopType, PersonnelCount) VALUES
('Проектный', 'Проектирование', 4), ('Расчетный', 'Проектирование', 5),
('Раскроя', 'Обработка', 5), ('Обработки', 'Обработка', 6),
('Сушильный', 'Сушка', 3), ('Покраски', 'Обработка', 5),
('Столярный', 'Обработка', 7), ('Изготовления мягкой мебели', 'Обработка', 5),
('Сборки', 'Сборка', 6), ('Упаковки', 'Сборка', 4);

-- Примеры продукции (ID проставлены вручную согласно спискам выше)
INSERT INTO Product (Title, ArticleNumber, MinCostPartner, ProductTypeID, MaterialTypeID) VALUES
('Комплект мебели для гостиной Ольха горная', 1549922, 160507, 1, 1),
('Прихожая Венге Винтаж', 3028272, 24970, 2, 2),
('Детский диван Выкатной', 7758953, 25990, 3, 3),
('Тумба под ТВ', 4028048, 12350, 6, 4);