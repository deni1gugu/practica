import tkinter as tk
from tkinter import ttk, messagebox
import requests

class FurnitureApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ООО 'Мебель' - Управление")
        self.root.geometry("900x600")

        self.tree = ttk.Treeview(root, columns=("id", "title", "art", "time", "cost"), show="headings")
        for c, h in zip(self.tree["columns"], ("ID", "Наименование", "Артикул", "Время", "Цена")):
            self.tree.heading(c, text=h); self.tree.column(c, width=100, anchor="center")
        self.tree.column("title", width=300, anchor="w")
        self.tree.pack(expand=True, fill="both", padx=20, pady=10)

        btn_f = tk.Frame(root)
        btn_f.pack(pady=10)
        tk.Button(btn_f, text="✚ Добавить товар", command=self.add_win, bg="#67BA7D", fg="white", width=15).pack(side="left", padx=5)
        tk.Button(btn_f, text="⚙ Цехи", command=self.ws_win, bg="#D1AD7E", width=15).pack(side="left", padx=5)
        tk.Button(btn_f, text="🔄 Обновить", command=self.load).pack(side="left", padx=5)

        self.load()

    def load(self):
        for i in self.tree.get_children(): self.tree.delete(i)
        try:
            r = requests.get("http://127.0.0.1:8000/products", timeout=5).json()
            for x in r: self.tree.insert("", "end", values=(x["id"], x["title"], x["article_number"], x["total_production_time"], x["min_cost"]))
        except Exception as e:
            print(f"Ошибка загрузки: {e}")

    def add_win(self):
        win = tk.Toplevel(self.root); win.title("Новый товар"); win.geometry("300x400"); win.grab_set()
        
        fields = {}
        for l, k in [("Название", "t"), ("Артикул", "a"), ("Цена", "c"), ("Время (ч)", "tm")]:
            tk.Label(win, text=l).pack(pady=5)
            e = tk.Entry(win); e.pack(); fields[k] = e

        def save():
            try:
                payload = {
                    "title": fields["t"].get(),
                    "articlenumber": int(fields["a"].get()),
                    "min_cost": float(fields["c"].get().replace(',', '.')),
                    "production_time": float(fields["tm"].get().replace(',', '.'))
                }
                res = requests.post("http://127.0.0.1:8000/products", json=payload)
                if res.status_code == 200:
                    messagebox.showinfo("OK", "Добавлено!"); win.destroy(); self.load()
                else:
                    messagebox.showerror("Ошибка", f"Сервер ответил: {res.text}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Проверь данные: {e}")

        tk.Button(win, text="СОХРАНИТЬ", command=save, bg="#67BA7D", fg="white").pack(pady=20)

    def ws_win(self):
        sel = self.tree.focus()
        if not sel: return messagebox.showwarning("!", "Выбери товар")
        p_id, p_title = self.tree.item(sel)["values"][0], self.tree.item(sel)["values"][1]
        
        win = tk.Toplevel(self.root); win.title(f"Цехи: {p_title}"); win.geometry("450x450")
        
        ws_tree = ttk.Treeview(win, columns=("n", "p", "t"), show="headings", height=8)
        for c, h in zip(("n", "p", "t"), ("Цех", "Люди", "Время")):
            ws_tree.heading(c, text=h); ws_tree.column(c, anchor="center")
        ws_tree.pack(fill="x", padx=10, pady=10)

        def ref():
            for i in ws_tree.get_children(): ws_tree.delete(i)
            r = requests.get(f"http://127.0.0.1:8000/products/{p_id}/workshops").json()
            for x in r: ws_tree.insert("", "end", values=(x["name"], x["people"], x["time"]))
        ref()

        f = tk.LabelFrame(win, text=" Назначить цех ", padx=10, pady=10)
        f.pack(fill="x", padx=10)
        tk.Label(f, text="№ Цеха:").grid(row=0, column=0); e_id = tk.Entry(f, width=8); e_id.grid(row=0, column=1)
        tk.Label(f, text="Люди:").grid(row=0, column=2); e_p = tk.Entry(f, width=8); e_p.grid(row=0, column=3)
        tk.Label(f, text="Время:").grid(row=1, column=0); e_t = tk.Entry(f, width=8); e_t.grid(row=1, column=1)

        def add_ws():
            p = {"workshop_id": int(e_id.get()), "people_count": int(e_p.get()), "production_time": float(e_t.get())}
            requests.post(f"http://127.0.0.1:8000/products/{p_id}/workshops", json=p)
            ref(); self.load()
        
        tk.Button(f, text="Добавить", command=add_ws, bg="#67BA7D", fg="white").grid(row=2, column=0, columnspan=4, sticky="we", pady=5)

if __name__ == "__main__":
    root = tk.Tk(); app = FurnitureApp(root); root.mainloop()