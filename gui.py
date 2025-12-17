import tkinter as tk
from tkinter import ttk, messagebox
import requests

class FurnitureApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ООО 'Мебель'")
        self.root.geometry("850x550")

        # Таблица
        columns = ("id", "title", "article_number", "total_production_time", "min_cost")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings")
        for col in columns: 
            self.tree.heading(col, text=col.replace('_', ' ').title())
            self.tree.column(col, width=120, anchor="center")
        self.tree.pack(expand=True, fill="both", padx=10, pady=10)

        # Кнопки
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="Добавить", command=self.open_form, bg="#67BA7D", fg="white").pack(side="left", padx=5)
        tk.Button(btn_frame, text="Обновить", command=self.load_data).pack(side="left", padx=5)

        self.load_data()

    def load_data(self):
        for i in self.tree.get_children(): self.tree.delete(i)
        try:
            res = requests.get("http://127.0.0.1:8000/products")
            for item in res.json():
                self.tree.insert("", "end", values=(item["id"], item["title"], item["article_number"], item["total_production_time"], item["min_cost"]))
        except: pass
import tkinter as tk
from tkinter import ttk, messagebox
import requests

class FurnitureApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ООО 'Мебель'")
        self.root.geometry("850x550")

        columns = ("id", "title", "article_number", "total_production_time", "min_cost")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings")
        for col in columns: 
            self.tree.heading(col, text=col.replace('_', ' ').title())
            self.tree.column(col, width=120, anchor="center")
        self.tree.pack(expand=True, fill="both", padx=10, pady=10)

        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="Добавить", command=self.open_form, bg="#67BA7D", fg="white").pack(side="left", padx=5)
        tk.Button(btn_frame, text="Обновить", command=self.load_data).pack(side="left", padx=5)

        self.load_data()

    def load_data(self):
        for i in self.tree.get_children(): self.tree.delete(i)
        try:
            res = requests.get("http://127.0.0.1:8000/products")
            for item in res.json():
                self.tree.insert("", "end", values=(item["id"], item["title"], item["article_number"], item["total_production_time"], item["min_cost"]))
        except: pass

    def open_form(self):
        form = tk.Toplevel(self.root)
        form.title("Новая продукция")
        form.geometry("350x400")
        
        fields = {}
        # Теперь 4 поля для ввода
        for txt in ["title", "article_number", "min_cost", "production_time"]:
            tk.Label(form, text=txt.replace('_', ' ').title() + ":").pack(pady=(5,0))
            e = tk.Entry(form)
            e.pack(pady=5)
            fields[txt] = e

        def save():
            try:
                payload = {
                    "title": fields["title"].get(), 
                    "articlenumber": int(fields["article_number"].get()), 
                    "min_cost": float(fields["min_cost"].get()),
                    "production_time": float(fields["production_time"].get()) # Отправляем время
                }
                res = requests.post("http://127.0.0.1:8000/products", json=payload)
                if res.status_code == 200:
                    messagebox.showinfo("Успех", "Товар и время производства добавлены!")
                    form.destroy()
                    self.load_data()
                else:
                    messagebox.showerror("Ошибка", "Сервер не смог сохранить данные")
            except ValueError:
                messagebox.showerror("Ошибка", "Артикул, цена и время должны быть числами!")

        tk.Button(form, text="Сохранить", command=save, bg="#67BA7D", fg="white", width=15).pack(pady=20)

if __name__ == "__main__":
    root = tk.Tk(); app = FurnitureApp(root); root.mainloop()
    def open_form(self):
        form = tk.Toplevel(self.root)
        form.geometry("300x300")
        
        fields = {}
        for txt in ["title", "article_number", "min_cost"]:
            tk.Label(form, text=txt).pack()
            e = tk.Entry(form); e.pack(); fields[txt] = e

        def save():
            payload = {"title": fields["title"].get(), "articlenumber": int(fields["article_number"].get()), "min_cost": float(fields["min_cost"].get())}
            requests.post("http://127.0.0.1:8000/products", json=payload)
            form.destroy(); self.load_data()

        tk.Button(form, text="Сохранить", command=save).pack(pady=10)

if __name__ == "__main__":
    root = tk.Tk(); app = FurnitureApp(root); root.mainloop()