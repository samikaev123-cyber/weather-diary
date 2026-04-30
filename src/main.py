import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from typing import List
import sys
import os

# Добавляем текущую папку в путь поиска модулей
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.models import WeatherRecord
from src.storage import Storage
from src.validator import WeatherValidator

class WeatherDiaryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather Diary - Дневник погоды")
        self.root.geometry("950x650")
        self.root.configure(bg='#f0f0f0')
        
        self.storage = Storage()
        self.records: List[WeatherRecord] = self.storage.load_records()
        self.filtered_records: List[WeatherRecord] = self.records.copy()
        
        self.setup_ui()
        self.refresh_table()
    
    def setup_ui(self):
        main_container = ttk.Frame(self.root, padding="10")
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Левая панель - форма добавления
        left_frame = ttk.LabelFrame(main_container, text="Добавить новую запись", padding="15")
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        self.entries = {}
        
        ttk.Label(left_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.entries['date'] = ttk.Entry(left_frame, width=35)
        self.entries['date'].grid(row=0, column=1, pady=5, padx=(10, 0))
        
        ttk.Label(left_frame, text="Температура (°C):").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.entries['temp'] = ttk.Entry(left_frame, width=35)
        self.entries['temp'].grid(row=1, column=1, pady=5, padx=(10, 0))
        
        ttk.Label(left_frame, text="Осадки (да/нет):").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.entries['precip'] = ttk.Entry(left_frame, width=35)
        self.entries['precip'].grid(row=2, column=1, pady=5, padx=(10, 0))
        
        ttk.Label(left_frame, text="Описание:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.entries['desc'] = scrolledtext.ScrolledText(left_frame, width=35, height=6)
        self.entries['desc'].grid(row=4, column=0, columnspan=2, pady=5)
        
        self.add_btn = ttk.Button(left_frame, text="Добавить запись", command=self.add_record)
        self.add_btn.grid(row=5, column=0, columnspan=2, pady=20)
        
        # Правая панель
        right_frame = ttk.Frame(main_container)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Фильтры
        filter_frame = ttk.LabelFrame(right_frame, text="Фильтрация", padding="10")
        filter_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(filter_frame, text="По дате:").pack(side=tk.LEFT, padx=5)
        self.filter_date_entry = ttk.Entry(filter_frame, width=15)
        self.filter_date_entry.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(filter_frame, text="Температура >").pack(side=tk.LEFT, padx=(20, 5))
        self.filter_temp_entry = ttk.Entry(filter_frame, width=8)
        self.filter_temp_entry.pack(side=tk.LEFT, padx=2)
        
        self.filter_btn = ttk.Button(filter_frame, text="Применить", command=self.apply_filter)
        self.filter_btn.pack(side=tk.LEFT, padx=10)
        
        self.clear_filter_btn = ttk.Button(filter_frame, text="Сбросить", command=self.clear_filter)
        self.clear_filter_btn.pack(side=tk.LEFT, padx=5)
        
        # Таблица
        table_frame = ttk.LabelFrame(right_frame, text="Записи", padding="10")
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ("ID", "Дата", "Температура", "Осадки", "Описание")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=20)
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        # Кнопка удаления
        self.delete_btn = ttk.Button(right_frame, text="Удалить запись", command=self.delete_record)
        self.delete_btn.pack(pady=10)
        
        # Статистика
        self.stats_label = ttk.Label(right_frame, text="", font=('Arial', 9))
        self.stats_label.pack()
    
    def add_record(self):
        date = self.entries['date'].get()
        temp_str = self.entries['temp'].get()
        precip_str = self.entries['precip'].get()
        description = self.entries['desc'].get("1.0", tk.END).strip()
        
        is_valid, msg = WeatherValidator.validate_date(date)
        if not is_valid:
            messagebox.showerror("Ошибка", msg)
            return
        
        is_valid, temp, msg = WeatherValidator.validate_temperature(temp_str)
        if not is_valid:
            messagebox.showerror("Ошибка", msg)
            return
        
        is_valid, precipitation, msg = WeatherValidator.validate_precipitation(precip_str)
        if not is_valid:
            messagebox.showerror("Ошибка", msg)
            return
        
        is_valid, msg = WeatherValidator.validate_description(description)
        if not is_valid:
            messagebox.showerror("Ошибка", msg)
            return
        
        new_record = WeatherRecord(
            date=date,
            temperature=temp,
            description=description,
            precipitation=precipitation
        )
        
        self.records.append(new_record)
        self.records.sort(key=lambda x: x.date)
        self.storage.save_records(self.records)
        
        self.apply_filter()
        
        # Очистка полей
        self.entries['date'].delete(0, tk.END)
        self.entries['temp'].delete(0, tk.END)
        self.entries['precip'].delete(0, tk.END)
        self.entries['desc'].delete("1.0", tk.END)
        
        messagebox.showinfo("Успех", "Запись добавлена!")
    
    def delete_record(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите запись")
            return
        
        item = self.tree.item(selection[0])
        record_id = int(item['values'][0])
        selected_record = self.filtered_records[record_id]
        
        if messagebox.askyesno("Подтверждение", f"Удалить запись за {selected_record.date}?"):
            self.records = [r for r in self.records if r.date != selected_record.date]
            self.storage.save_records(self.records)
            self.apply_filter()
    
    def apply_filter(self):
        filter_date = self.filter_date_entry.get().strip()
        temp_str = self.filter_temp_entry.get().strip()
        
        temp_threshold = None
        if temp_str:
            try:
                temp_threshold = float(temp_str)
            except ValueError:
                messagebox.showerror("Ошибка", "Введите число")
                return
        
        self.filtered_records = [
            record for record in self.records
            if record.matches_filter(filter_date, temp_threshold, ">")
        ]
        
        self.refresh_table()
    
    def clear_filter(self):
        self.filter_date_entry.delete(0, tk.END)
        self.filter_temp_entry.delete(0, tk.END)
        self.apply_filter()
    
    def refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        for idx, record in enumerate(self.filtered_records):
            precip_text = "Да" if record.precipitation else "Нет"
            self.tree.insert("", tk.END, values=(
                idx, record.date, f"{record.temperature}°C", 
                precip_text, record.description[:50]
            ))
        
        total = len(self.records)
        filtered = len(self.filtered_records)
        self.stats_label.config(text=f"Всего: {total} | Показано: {filtered}")

def main():
    root = tk.Tk()
    app = WeatherDiaryApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()