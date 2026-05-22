import random
import tkinter as tk
from tkinter import messagebox, ttk


def reliability_star(n, pv, pk, pc):
    # Для "зірки" мережа працює лише якщо справні центр, усі вузли та всі канали.
    return pc * (pv * pk) ** n


def reliability_ring(n, pv, pk):
    # У кільці кількість вузлів і каналів вважається однаковою.
    return (pv ** n) * (pk ** n)


def monte_carlo_star(n, pv, pk, pc, experiments):
    success = 0

    for _ in range(experiments):
        # Один експеримент імітує випадковий стан усіх елементів мережі.
        center = random.random() <= pc
        nodes = all(random.random() <= pv for _ in range(n))
        channels = all(random.random() <= pk for _ in range(n))

        if center and nodes and channels:
            success += 1

    return success / experiments


def monte_carlo_ring(n, pv, pk, experiments):
    success = 0

    for _ in range(experiments):
        # Для кільця успіхом вважаємо випадок, коли не відмовив жоден вузол або канал.
        nodes = all(random.random() <= pv for _ in range(n))
        channels = all(random.random() <= pk for _ in range(n))

        if nodes and channels:
            success += 1

    return success / experiments


class ReliabilityApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Моделювання надійності мережі")
        self.geometry("760x560")
        self.minsize(680, 500)

        self._configure_style()
        self._create_variables()
        self._create_widgets()

    def _configure_style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background="#f5f7fb")
        style.configure("Header.TLabel", background="#f5f7fb", font=("Arial", 16, "bold"))
        style.configure("TLabel", background="#f5f7fb", font=("Arial", 10))
        style.configure("TButton", font=("Arial", 10), padding=6)
        style.configure("TRadiobutton", background="#f5f7fb", font=("Arial", 10))
        style.configure("Result.TLabel", background="#ffffff", font=("Arial", 11), padding=10)
        style.configure("Treeview", font=("Arial", 10), rowheight=26)
        style.configure("Treeview.Heading", font=("Arial", 10, "bold"))

    def _create_variables(self):
        self.topology_var = tk.StringVar(value="star")
        self.n_var = tk.StringVar(value="5")
        self.pv_var = tk.StringVar(value="0.95")
        self.pk_var = tk.StringVar(value="0.90")
        self.pc_var = tk.StringVar(value="0.98")
        self.experiments_var = tk.StringVar(value="10000")

    def _create_widgets(self):
        main = ttk.Frame(self, padding=16)
        main.pack(fill="both", expand=True)

        ttk.Label(main, text="Моделювання надійності мережі", style="Header.TLabel").pack(anchor="w")

        content = ttk.Frame(main)
        content.pack(fill="both", expand=True, pady=(14, 0))

        left = ttk.Frame(content)
        left.pack(side="left", fill="y", padx=(0, 16))

        right = ttk.Frame(content)
        right.pack(side="right", fill="both", expand=True)

        self._create_input_panel(left)
        self._create_result_panel(right)

    def _create_input_panel(self, parent):
        input_frame = ttk.LabelFrame(parent, text="Вхідні дані", padding=12)
        input_frame.pack(fill="x")

        ttk.Label(input_frame, text="Топологія").grid(row=0, column=0, sticky="w", pady=(0, 6))
        ttk.Radiobutton(
            input_frame,
            text="Зірка",
            value="star",
            variable=self.topology_var,
            command=self._update_center_state,
        ).grid(row=1, column=0, sticky="w")
        ttk.Radiobutton(
            input_frame,
            text="Кільце",
            value="ring",
            variable=self.topology_var,
            command=self._update_center_state,
        ).grid(row=1, column=1, sticky="w")

        self._add_entry(input_frame, "Кількість вузлів n", self.n_var, 2)
        self._add_entry(input_frame, "Надійність вузла Pv", self.pv_var, 4)
        self._add_entry(input_frame, "Надійність каналу Pk", self.pk_var, 6)
        self.pc_entry = self._add_entry(input_frame, "Надійність центру Pc", self.pc_var, 8)
        self._add_entry(input_frame, "Кількість експериментів", self.experiments_var, 10)

        buttons = ttk.Frame(parent)
        buttons.pack(fill="x", pady=14)

        ttk.Button(buttons, text="Розрахувати", command=self.calculate_one).pack(fill="x", pady=3)
        ttk.Button(buttons, text="Порівняти", command=self.compare).pack(fill="x", pady=3)
        ttk.Button(buttons, text="Показати таблицю", command=self.show_table).pack(fill="x", pady=3)
        ttk.Button(buttons, text="Монте-Карло", command=self.simulate).pack(fill="x", pady=3)
        ttk.Button(buttons, text="Очистити результат", command=self.clear_results).pack(fill="x", pady=3)

        self._update_center_state()

    def _add_entry(self, parent, label, variable, row):
        ttk.Label(parent, text=label).grid(row=row, column=0, columnspan=2, sticky="w", pady=(10, 2))
        entry = ttk.Entry(parent, textvariable=variable, width=26)
        entry.grid(row=row + 1, column=0, columnspan=2, sticky="ew")
        parent.columnconfigure(0, weight=1)
        parent.columnconfigure(1, weight=1)
        return entry

    def _create_result_panel(self, parent):
        result_frame = ttk.LabelFrame(parent, text="Результат", padding=12)
        result_frame.pack(fill="x")

        self.result_label = ttk.Label(
            result_frame,
            text="Введіть дані та натисніть потрібну дію.",
            style="Result.TLabel",
            justify="left",
            anchor="nw",
        )
        self.result_label.pack(fill="x")

        table_frame = ttk.LabelFrame(parent, text="Таблиця", padding=12)
        table_frame.pack(fill="both", expand=True, pady=(14, 0))

        columns = ("nodes", "star", "ring")
        self.table = ttk.Treeview(table_frame, columns=columns, show="headings")
        self.table.heading("nodes", text="Вузлів")
        self.table.heading("star", text="Зірка")
        self.table.heading("ring", text="Кільце")
        self.table.column("nodes", width=90, anchor="center")
        self.table.column("star", width=140, anchor="center")
        self.table.column("ring", width=140, anchor="center")
        self.table.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        scrollbar.pack(side="right", fill="y")
        self.table.configure(yscrollcommand=scrollbar.set)

    def _update_center_state(self):
        # Надійність центрального вузла потрібна тільки для топології "зірка".
        state = "normal" if self.topology_var.get() == "star" else "disabled"
        self.pc_entry.configure(state=state)

    def _read_inputs(self, need_experiments=False):
        # Усі дані з форми зберігаються як рядки, тому тут одразу перетворюємо й перевіряємо їх.
        try:
            n = int(self.n_var.get())
            pv = float(self.pv_var.get())
            pk = float(self.pk_var.get())
            pc = float(self.pc_var.get())
        except ValueError:
            raise ValueError("Потрібно ввести коректні числа.")

        if n <= 1:
            raise ValueError("Кількість вузлів має бути більше 1.")
        if not 0 <= pv <= 1:
            raise ValueError("Pv має бути від 0 до 1.")
        if not 0 <= pk <= 1:
            raise ValueError("Pk має бути від 0 до 1.")
        if not 0 <= pc <= 1:
            raise ValueError("Pc має бути від 0 до 1.")

        if need_experiments:
            # Кількість експериментів потрібна тільки для імітаційного моделювання.
            try:
                experiments = int(self.experiments_var.get())
            except ValueError:
                raise ValueError("Кількість експериментів має бути цілим числом.")
            if experiments <= 0:
                raise ValueError("Кількість експериментів має бути більше 0.")
            return n, pv, pk, pc, experiments

        return n, pv, pk, pc

    def _show_error(self, error):
        messagebox.showerror("Помилка введення", str(error))

    def _set_result(self, text):
        self.result_label.configure(text=text)

    def _clear_table(self):
        for row in self.table.get_children():
            self.table.delete(row)

    def calculate_one(self):
        try:
            n, pv, pk, pc = self._read_inputs()
        except ValueError as error:
            self._show_error(error)
            return

        if self.topology_var.get() == "star":
            result = reliability_star(n, pv, pk, pc)
            self._set_result(f"Надійність мережі 'зірка': {result:.4f}")
        else:
            result = reliability_ring(n, pv, pk)
            self._set_result(f"Надійність мережі 'кільце': {result:.4f}")

    def compare(self):
        try:
            n, pv, pk, pc = self._read_inputs()
        except ValueError as error:
            self._show_error(error)
            return

        star = reliability_star(n, pv, pk, pc)
        ring = reliability_ring(n, pv, pk)

        if star > ring:
            winner = "Більш надійною є топологія 'зірка'."
        elif ring > star:
            winner = "Більш надійною є топологія 'кільце'."
        else:
            winner = "Обидві топології мають однакову надійність."

        self._set_result(
            "Порівняння топологій:\n"
            f"Зірка:  {star:.4f}\n"
            f"Кільце: {ring:.4f}\n"
            f"{winner}"
        )

    def show_table(self):
        try:
            _, pv, pk, pc = self._read_inputs()
        except ValueError as error:
            self._show_error(error)
            return

        self._clear_table()
        for n in range(2, 16):
            # Таблиця показує, як змінюється надійність при збільшенні кількості вузлів.
            star = reliability_star(n, pv, pk, pc)
            ring = reliability_ring(n, pv, pk)
            self.table.insert("", "end", values=(n, f"{star:.4f}", f"{ring:.4f}"))

        self._set_result("Таблицю залежності надійності від кількості вузлів побудовано.")

    def simulate(self):
        try:
            n, pv, pk, pc, experiments = self._read_inputs(need_experiments=True)
        except ValueError as error:
            self._show_error(error)
            return

        star_formula = reliability_star(n, pv, pk, pc)
        ring_formula = reliability_ring(n, pv, pk)
        star_sim = monte_carlo_star(n, pv, pk, pc, experiments)
        ring_sim = monte_carlo_ring(n, pv, pk, experiments)

        self._set_result(
            "Результати моделювання:\n"
            f"Зірка за формулою:  {star_formula:.4f}\n"
            f"Зірка Монте-Карло:  {star_sim:.4f}\n"
            f"Кільце за формулою: {ring_formula:.4f}\n"
            f"Кільце Монте-Карло: {ring_sim:.4f}"
        )

    def clear_results(self):
        self._set_result("Введіть дані та натисніть потрібну дію.")
        self._clear_table()


if __name__ == "__main__":
    app = ReliabilityApp()
    app.mainloop()
