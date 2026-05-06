import json
import os
from datetime import datetime
from tkinter import *
from tkinter import ttk, messagebox

class WeatherDiary:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather Diary - Дневник погоды")
        self.root.geometry("950x700")
        self.root.resizable(True, True)

        # Файл для хранения данных
        self.data_file = "weather_data.json"
        self.records = self.load_records()

        # Переменные для фильтрации
        self.filter_date = StringVar(value="")
        self.filter_temp_min = StringVar(value="")
        self.filter_temp_max = StringVar(value="")

        self.create_widgets()
        self.update_table()

    def create_widgets(self):
        # Рамка для ввода данных
        input_frame = LabelFrame(self.root, text="➕ Добавление записи о погоде", padx=15, pady=10, 
                                  font=("Arial", 12, "bold"))
        input_frame.pack(fill="x", padx=10, pady=5)

        # Поля ввода
        Label(input_frame, text="Дата (ДД.ММ.ГГГГ):", font=("Arial", 10)).grid(row=0, column=0, sticky="e", padx=5, pady=8)
        self.date_entry = Entry(input_frame, width=20, font=("Arial", 10))
        self.date_entry.grid(row=0, column=1, padx=5, pady=8)
        
        Button(input_frame, text="Сегодня", command=self.set_today_date,
               font=("Arial", 8), width=8).grid(row=0, column=2, padx=2)

        Label(input_frame, text="Температура (°C):", font=("Arial", 10)).grid(row=0, column=3, sticky="e", padx=5, pady=8)
        self.temp_entry = Entry(input_frame, width=15, font=("Arial", 10))
        self.temp_entry.grid(row=0, column=4, padx=5, pady=8)

        Label(input_frame, text="Описание погоды:", font=("Arial", 10)).grid(row=1, column=0, sticky="e", padx=5, pady=8)
        self.desc_entry = Entry(input_frame, width=50, font=("Arial", 10))
        self.desc_entry.grid(row=1, column=1, columnspan=4, padx=5, pady=8, sticky="w")

        Label(input_frame, text="Осадки:", font=("Arial", 10)).grid(row=2, column=0, sticky="e", padx=5, pady=8)
        self.precipitation_var = StringVar(value="Нет")
        frame_precip = Frame(input_frame)
        frame_precip.grid(row=2, column=1, columnspan=2, sticky="w")
        Radiobutton(frame_precip, text="Да", variable=self.precipitation_var, value="Да").pack(side="left", padx=5)
        Radiobutton(frame_precip, text="Нет", variable=self.precipitation_var, value="Нет").pack(side="left", padx=5)

        # Кнопка добавления
        add_btn = Button(input_frame, text="☁️ Добавить запись", command=self.add_record,
                        bg="#4CAF50", fg="white", font=("Arial", 10, "bold"), padx=20, pady=5)
        add_btn.grid(row=3, column=0, columnspan=5, pady=10)

        # Рамка для фильтрации
        filter_frame = LabelFrame(self.root, text="🔍 Фильтрация записей", padx=15, pady=10, 
                                   font=("Arial", 12, "bold"))
        filter_frame.pack(fill="x", padx=10, pady=5)

        Label(filter_frame, text="Дата (ДД.ММ.ГГГГ):", font=("Arial", 10)).grid(row=0, column=0, sticky="e", padx=5, pady=5)
        self.filter_date_entry = Entry(filter_frame, textvariable=self.filter_date, width=15, font=("Arial", 10))
        self.filter_date_entry.grid(row=0, column=1, padx=5, pady=5)

        Label(filter_frame, text="Температура от (°C):", font=("Arial", 10)).grid(row=0, column=2, sticky="e", padx=5, pady=5)
        self.filter_min_entry = Entry(filter_frame, textvariable=self.filter_temp_min, width=10, font=("Arial", 10))
        self.filter_min_entry.grid(row=0, column=3, padx=5, pady=5)

        Label(filter_frame, text="до (°C):", font=("Arial", 10)).grid(row=0, column=4, sticky="e", padx=5, pady=5)
        self.filter_max_entry = Entry(filter_frame, textvariable=self.filter_temp_max, width=10, font=("Arial", 10))
        self.filter_max_entry.grid(row=0, column=5, padx=5, pady=5)

        Button(filter_frame, text="🔎 Применить фильтр", command=self.apply_filter,
               bg="#2196F3", fg="white", font=("Arial", 9, "bold"), padx=10).grid(row=1, column=0, columnspan=3, pady=5)
        
        Button(filter_frame, text="🔄 Сбросить фильтр", command=self.reset_filter,
               bg="#FF9800", fg="white", font=("Arial", 9, "bold"), padx=10).grid(row=1, column=3, columnspan=3, pady=5)

        # Рамка для таблицы записей
        table_frame = LabelFrame(self.root, text="📋 История погоды", padx=10, pady=10, 
                                  font=("Arial", 12, "bold"))
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Таблица с прокруткой
        scroll_y = Scrollbar(table_frame)
        scroll_y.pack(side="right", fill="y")

        scroll_x = Scrollbar(table_frame, orient="horizontal")
        scroll_x.pack(side="bottom", fill="x")

        self.tree = ttk.Treeview(table_frame, yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set,
                                 columns=("ID", "Дата", "Температура", "Описание", "Осадки"), 
                                 show="headings", height=12)

        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)

        # Настройка колонок
        self.tree.heading("ID", text="№")
        self.tree.heading("Дата", text="Дата")
        self.tree.heading("Температура", text="Температура (°C)")
        self.tree.heading("Описание", text="Описание погоды")
        self.tree.heading("Осадки", text="Осадки")

        self.tree.column("ID", width=50, anchor="center")
        self.tree.column("Дата", width=100, anchor="center")
        self.tree.column("Температура", width=100, anchor="center")
        self.tree.column("Описание", width=400)
        self.tree.column("Осадки", width=80, anchor="center")

        self.tree.pack(fill="both", expand=True)

        # Кнопки управления
        control_frame = Frame(self.root)
        control_frame.pack(fill="x", padx=10, pady=10)

        Button(control_frame, text="🗑 Удалить выбранную", command=self.delete_record,
               bg="#f44336", fg="white", font=("Arial", 9, "bold"), padx=10).pack(side="left", padx=5)
        
        Button(control_frame, text="✏️ Редактировать", command=self.edit_record,
               bg="#FF9800", fg="white", font=("Arial", 9, "bold"), padx=10).pack(side="left", padx=5)
        
        Button(control_frame, text="💾 Сохранить данные", command=self.save_records_manual,
               bg="#2196F3", fg="white", font=("Arial", 9, "bold"), padx=10).pack(side="left", padx=5)
        
        Button(control_frame, text="📊 Статистика", command=self.show_statistics,
               bg="#9C27B0", fg="white", font=("Arial", 9, "bold"), padx=10).pack(side="left", padx=5)
        
        Button(control_frame, text="📤 Экспорт в CSV", command=self.export_to_csv,
               bg="#607D8B", fg="white", font=("Arial", 9, "bold"), padx=10).pack(side="left", padx=5)

        # Статусная строка
        self.status_label = Label(self.root, text="✅ Готово", bd=1, relief=SUNKEN, anchor=W, 
                                   font=("Arial", 9), bg="#f0f0f0")
        self.status_label.pack(side="bottom", fill="x")

        # Информационная строка
        self.info_label = Label(self.root, text="", font=("Arial", 9), fg="#666")
        self.info_label.pack(side="bottom", fill="x", pady=2)

    def set_today_date(self):
        """Установка сегодняшней даты"""
        today = datetime.now().strftime("%d.%m.%Y")
        self.date_entry.delete(0, END)
        self.date_entry.insert(0, today)

    def add_record(self):
        """Добавление новой записи о погоде"""
        date_str = self.date_entry.get().strip()
        temp_str = self.temp_entry.get().strip()
        description = self.desc_entry.get().strip()
        precipitation = self.precipitation_var.get()

        # Проверка даты
        if not date_str:
            messagebox.showerror("Ошибка", "Введите дату!")
            return
        
        try:
            date = datetime.strptime(date_str, "%d.%m.%Y")
        except ValueError:
            messagebox.showerror("Ошибка", "Неверный формат даты! Используйте ДД.ММ.ГГГГ")
            return

        # Проверка температуры
        if not temp_str:
            messagebox.showerror("Ошибка", "Введите температуру!")
            return
        
        try:
            temp = float(temp_str)
        except ValueError:
            messagebox.showerror("Ошибка", "Температура должна быть числом!")
            return

        # Проверка описания
        if not description:
            messagebox.showerror("Ошибка", "Введите описание погоды!")
            return

        # Добавление записи
        record = {
            "id": self.get_next_id(),
            "date": date_str,
            "temperature": temp,
            "description": description,
            "precipitation": precipitation
        }
        
        self.records.append(record)
        self.save_records()
        self.clear_inputs()
        self.update_table()
        self.status_label.config(text=f"✅ Запись на {date_str} добавлена!")
        messagebox.showinfo("Успех", "Запись о погоде успешно добавлена!")

    def delete_record(self):
        """Удаление выбранной записи"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите запись для удаления!")
            return

        if messagebox.askyesno("Подтверждение", "Удалить выбранную запись?"):
            item = self.tree.item(selected[0])
            record_id = int(item['values'][0])
            
            # Находим дату для сообщения
            record = next((r for r in self.records if r['id'] == record_id), None)
            
            # Удаляем запись
            self.records = [r for r in self.records if r['id'] != record_id]
            self.save_records()
            self.update_table()
            if record:
                self.status_label.config(text=f"🗑 Запись на {record['date']} удалена")

    def edit_record(self):
        """Редактирование выбранной записи"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите запись для редактирования!")
            return

        item = self.tree.item(selected[0])
        record_id = int(item['values'][0])
        record = next((r for r in self.records if r['id'] == record_id), None)
        
        if record:
            # Заполняем поля для редактирования
            self.date_entry.delete(0, END)
            self.date_entry.insert(0, record['date'])
            self.temp_entry.delete(0, END)
            self.temp_entry.insert(0, str(record['temperature']))
            self.desc_entry.delete(0, END)
            self.desc_entry.insert(0, record['description'])
            self.precipitation_var.set(record['precipitation'])
            
            # Удаляем старую запись
            self.records = [r for r in self.records if r['id'] != record_id]
            self.save_records()
            self.update_table()
            self.status_label.config(text=f"✏️ Редактирование записи на {record['date']}")

    def apply_filter(self):
        """Применение фильтрации"""
        self.update_table()

    def reset_filter(self):
        """Сброс фильтров"""
        self.filter_date.set("")
        self.filter_temp_min.set("")
        self.filter_temp_max.set("")
        self.update_table()
        self.status_label.config(text="🔄 Фильтры сброшены")

    def update_table(self, records=None):
        """Обновление таблицы с учётом фильтров"""
        # Очищаем таблицу
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Фильтруем записи
        filtered_records = self.filter_records() if records is None else records
        
        # Сортируем по дате (новые сверху)
        filtered_records.sort(key=lambda x: datetime.strptime(x['date'], "%d.%m.%Y"), reverse=True)
        
        # Отображаем отфильтрованные записи
        for record in filtered_records:
            self.tree.insert("", "end", values=(
                record['id'],
                record['date'],
                f"{record['temperature']:.1f}",
                record['description'],
                record['precipitation']
            ))
        
        # Обновляем информационную строку
        total = len(self.records)
        filtered = len(filtered_records)
        
        if filtered != total:
            self.info_label.config(text=f"📊 Показано: {filtered} из {total} записей")
        else:
            # Подсчёт средней температуры
            if total > 0:
                avg_temp = sum(r['temperature'] for r in self.records) / total
                self.info_label.config(text=f"📊 Всего записей: {total} | Средняя температура: {avg_temp:.1f}°C")
            else:
                self.info_label.config(text=f"📊 Всего записей: {total}")

    def filter_records(self):
        """Фильтрация записей по дате и температуре"""
        filtered = self.records.copy()
        
        # Фильтр по дате
        date_filter = self.filter_date.get().strip()
        if date_filter:
            try:
                datetime.strptime(date_filter, "%d.%m.%Y")
                filtered = [r for r in filtered if r['date'] == date_filter]
            except ValueError:
                pass
        
        # Фильтр по температуре (от)
        temp_min_str = self.filter_temp_min.get().strip()
        if temp_min_str:
            try:
                temp_min = float(temp_min_str)
                filtered = [r for r in filtered if r['temperature'] >= temp_min]
            except ValueError:
                pass
        
        # Фильтр по температуре (до)
        temp_max_str = self.filter_temp_max.get().strip()
        if temp_max_str:
            try:
                temp_max = float(temp_max_str)
                filtered = [r for r in filtered if r['temperature'] <= temp_max]
            except ValueError:
                pass
        
        return filtered

    def show_statistics(self):
        """Показывает статистику по погоде"""
        if not self.records:
            messagebox.showinfo("Статистика", "Нет записей о погоде!")
            return
        
        total = len(self.records)
        avg_temp = sum(r['temperature'] for r in self.records) / total
        max_temp = max(self.records, key=lambda x: x['temperature'])
        min_temp = min(self.records, key=lambda x: x['temperature'])
        
        # Количество дней с осадками
        rainy_days = sum(1 for r in self.records if r['precipitation'] == "Да")
        
        # Статистика по месяцам
        month_stats = {}
        for record in self.records:
            month = record['date'][3:]  # ММ.ГГГГ
            month_stats[month] = month_stats.get(month, 0) + 1
        
        most_records_month = max(month_stats.items(), key=lambda x: x[1]) if month_stats else ("Нет", 0)
        
        stats_text = f"""📊 СТАТИСТИКА ПОГОДЫ

📅 Всего записей: {total}
🌡️ Средняя температура: {avg_temp:.1f}°C
🔥 Максимальная температура: {max_temp['temperature']:.1f}°C ({max_temp['date']})
❄️ Минимальная температура: {min_temp['temperature']:.1f}°C ({min_temp['date']})
☔ Дней с осадками: {rainy_days} ({rainy_days/total*100:.1f}%)
☀️ Дней без осадков: {total - rainy_days} ({(total-rainy_days)/total*100:.1f}%)

📆 Больше всего записей в: {most_records_month[0]} ({most_records_month[1]} записей)"""
        
        # Добавляем топ-5 самых холодных и тёплых дней
        coldest = sorted(self.records, key=lambda x: x['temperature'])[:3]
        warmest = sorted(self.records, key=lambda x: x['temperature'], reverse=True)[:3]
        
        stats_text += "\n\n❄️ Самые холодные дни:"
        for r in coldest:
            stats_text += f"\n   • {r['date']}: {r['temperature']:.1f}°C - {r['description']}"
        
        stats_text += "\n\n🔥 Самые тёплые дни:"
        for r in warmest:
            stats_text += f"\n   • {r['date']}: {r['temperature']:.1f}°C - {r['description']}"
        
        messagebox.showinfo("📊 Статистика погоды", stats_text)

    def export_to_csv(self):
        """Экспорт данных в CSV файл"""
        if not self.records:
            messagebox.showwarning("Внимание", "Нет данных для экспорта!")
            return
        
        try:
            filename = f"weather_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            with open(filename, 'w', encoding='utf-8') as f:
                # Заголовки
                f.write("ID,Дата,Температура (°C),Описание,Осадки\n")
                # Данные
                for record in self.records:
                    f.write(f"{record['id']},{record['date']},{record['temperature']:.1f},{record['description']},{record['precipitation']}\n")
            
            messagebox.showinfo("Успех", f"Данные экспортированы в файл: {filename}")
            self.status_label.config(text=f"📤 Экспорт выполнен в файл {filename}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось экспортировать данные: {e}")

    def clear_inputs(self):
        """Очистка полей ввода"""
        self.date_entry.delete(0, END)
        self.temp_entry.delete(0, END)
        self.desc_entry.delete(0, END)
        self.precipitation_var.set("Нет")

    def get_next_id(self):
        """Получение следующего ID"""
        if not self.records:
            return 1
        return max(r['id'] for r in self.records) + 1

    def save_records(self):
        """Автоматическое сохранение в JSON"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.records, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить данные: {e}")

    def save_records_manual(self):
        """Ручное сохранение с уведомлением"""
        self.save_records()
        messagebox.showinfo("Успех", "Данные сохранены в файл weather_data.json")
        self.status_label.config(text="💾 Данные сохранены в JSON")

    def load_records(self):
        """Загрузка записей из JSON файла"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                return []
        return []

if __name__ == "__main__":
    root = Tk()
    app = WeatherDiary(root)
    root.mainloop()