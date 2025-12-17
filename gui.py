import tkinter as tk
from tkinter import ttk
import requests
from PIL import Image, ImageTk

class FurnitureApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ООО 'Мебель' - Учет продукции")
        self.root.geometry("800x500")
        self.root.configure(bg="#f0f0f0")

        # 1. Логотип и заголовок
        header_frame = tk.Frame(self.root, bg="#f0f0f0")
        header_frame.pack(fill="x", pady=10)
        
        try:
            # Путь к твоему логотипу в папке resources
            img = Image.open("logo.png").resize((60, 60))
            self.logo = ImageTk.PhotoImage(img)
            tk.Label(header_frame, image=self.logo, bg="#f0f0f0").pack(side="left", padx=20)
        except:
            tk.Label(header_frame, text="[M]", font=("Arial", 24, "bold"), fg="#333").pack(side="left", padx=20)

        tk.Label(header_frame, text="Список продукции", font=("Arial", 18, "bold"), bg="#f0f0f0").pack(side="left")

        # 2. Таблица
        style = ttk.Style()
        style.configure("Treeview", rowheight=30, font=("Arial", 10))
        style.configure("Treeview.Heading", font=("Arial", 11, "bold"))

        self.tree = ttk.Treeview(self.root, columns=("ID", "Title", "Article", "Time"), show="headings")
        self.tree.heading("ID", text="ID")
        self.tree.heading("Title", text="Наименование")
        self.tree.heading("Article", text="Артикул")
        self.tree.heading("Time", text="Время производства (ч)")
        
        self.tree.column("ID", width=50, anchor="center")
        self.tree.column("Title", width=350)
        self.tree.column("Article", width=150, anchor="center")
        self.tree.column("Time", width=150, anchor="center")
        
        self.tree.pack(expand=True, fill="both", padx=20, pady=20)

        self.load_data()

    def load_data(self):
        try:
            # Запрос к твоему бэкенду
            response = requests.get("http://127.0.0.1:8000/products")
            if response.status_code == 200:
                data = response.json()
                for item in data:
                    self.tree.insert("", "end", values=(
                        item["id"], 
                        item["title"], 
                        item.get("article_number", "—"), 
                        item.get("total_production_time", 0)
                    ))
            else:
                print(f"Ошибка сервера: {response.status_code}")
        except Exception as e:
            print(f"Ошибка подключения к бэкенду: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    # Установка иконки окна (если есть icon.ico в папке)
    try:
        root.iconbitmap("resources/icon.ico")
    except:
        pass
        
    app = FurnitureApp(root)
    root.mainloop()