import csv
import random
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk


def reliability_star(n, pv, pk, pc):
    # Для "зірки" мережа працює лише якщо справні центр, усі вузли та всі канали.
    return pc * (pv * pk) ** n


def reliability_ring(n, pv, pk):
    # У кільці кількість вузлів і каналів вважається однаковою.
    return (pv ** n) * (pk ** n)


def reliability_bus(n, pv, pk):
    # Для шини всі вузли залежать від одного спільного каналу передачі.
    return (pv ** n) * pk


def reliability_tree(n, pv, pk):
    # Дерево з n вузлів має n - 1 каналів між ними.
    return (pv ** n) * (pk ** (n - 1))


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


def monte_carlo_bus(n, pv, pk, experiments):
    success = 0

    for _ in range(experiments):
        # У шині перевіряємо всі вузли і спільний канал.
        nodes = all(random.random() <= pv for _ in range(n))
        bus_channel = random.random() <= pk

        if nodes and bus_channel:
            success += 1

    return success / experiments


def monte_carlo_tree(n, pv, pk, experiments):
    success = 0

    for _ in range(experiments):
        # Для дерева з n вузлів потрібно n - 1 справних каналів.
        nodes = all(random.random() <= pv for _ in range(n))
        channels = all(random.random() <= pk for _ in range(n - 1))

        if nodes and channels:
            success += 1

    return success / experiments


TOPOLOGY_LABELS = {
    "star": "Зірка",
    "ring": "Кільце",
    "bus": "Шина",
    "tree": "Дерево",
}


class ReliabilityApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Моделювання надійності мережі")
        self.geometry("820x640")
        self.minsize(760, 600)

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
        ttk.Radiobutton(
            input_frame,
            text="Шина",
            value="bus",
            variable=self.topology_var,
            command=self._update_center_state,
        ).grid(row=2, column=0, sticky="w", pady=(4, 0))
        ttk.Radiobutton(
            input_frame,
            text="Дерево",
            value="tree",
            variable=self.topology_var,
            command=self._update_center_state,
        ).grid(row=2, column=1, sticky="w", pady=(4, 0))

        self._add_entry(input_frame, "Кількість вузлів n", self.n_var, 3)
        self._add_entry(input_frame, "Надійність вузла Pv", self.pv_var, 5)
        self._add_entry(input_frame, "Надійність каналу Pk", self.pk_var, 7)
        self.pc_entry = self._add_entry(input_frame, "Надійність центру Pc", self.pc_var, 9)
        self._add_entry(input_frame, "Кількість експериментів", self.experiments_var, 11)

        buttons = ttk.Frame(parent)
        buttons.pack(fill="x", pady=14)

        ttk.Button(buttons, text="Розрахувати", command=self.calculate_one).pack(fill="x", pady=3)
        ttk.Button(buttons, text="Порівняти", command=self.compare).pack(fill="x", pady=3)
        ttk.Button(buttons, text="Показати таблицю", command=self.show_table).pack(fill="x", pady=3)
        ttk.Button(buttons, text="Монте-Карло", command=self.simulate).pack(fill="x", pady=3)
        ttk.Button(buttons, text="Імпортувати з файлу", command=self.import_from_file).pack(fill="x", pady=3)
        ttk.Button(buttons, text="Експортувати в TXT", command=self.export_to_txt).pack(fill="x", pady=3)
        ttk.Button(buttons, text="Експортувати в CSV", command=self.export_to_csv).pack(fill="x", pady=3)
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

        columns = ("nodes", "star", "ring", "bus", "tree")
        self.table = ttk.Treeview(table_frame, columns=columns, show="headings")
        self.table.heading("nodes", text="Вузлів")
        self.table.heading("star", text="Зірка")
        self.table.heading("ring", text="Кільце")
        self.table.heading("bus", text="Шина")
        self.table.heading("tree", text="Дерево")
        self.table.column("nodes", width=90, anchor="center")
        self.table.column("star", width=110, anchor="center")
        self.table.column("ring", width=110, anchor="center")
        self.table.column("bus", width=110, anchor="center")
        self.table.column("tree", width=110, anchor="center")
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

    def _calculate_reliability(self, topology, n, pv, pk, pc):
        if topology == "star":
            return reliability_star(n, pv, pk, pc)
        if topology == "ring":
            return reliability_ring(n, pv, pk)
        if topology == "bus":
            return reliability_bus(n, pv, pk)
        if topology == "tree":
            return reliability_tree(n, pv, pk)
        raise ValueError("Невідома топологія.")

    def _simulate_reliability(self, topology, n, pv, pk, pc, experiments):
        if topology == "star":
            return monte_carlo_star(n, pv, pk, pc, experiments)
        if topology == "ring":
            return monte_carlo_ring(n, pv, pk, experiments)
        if topology == "bus":
            return monte_carlo_bus(n, pv, pk, experiments)
        if topology == "tree":
            return monte_carlo_tree(n, pv, pk, experiments)
        raise ValueError("Невідома топологія.")

    def _normalize_import_key(self, key):
        aliases = {
            "topology": "topology",
            "topologia": "topology",
            "топологія": "topology",
            "топология": "topology",
            "тип топології": "topology",
            "n": "n",
            "nodes": "n",
            "вузли": "n",
            "кількість вузлів": "n",
            "pv": "pv",
            "надійність вузла": "pv",
            "pk": "pk",
            "надійність каналу": "pk",
            "pc": "pc",
            "надійність центру": "pc",
            "experiments": "experiments",
            "експерименти": "experiments",
            "кількість експериментів": "experiments",
        }
        return aliases.get(key.strip().lower())

    def _normalize_topology_value(self, value):
        normalized = value.strip().lower()
        if normalized in ("star", "зірка", "зіркова"):
            return "star"
        if normalized in ("ring", "кільце", "кільцева"):
            return "ring"
        if normalized in ("bus", "шина", "шинна"):
            return "bus"
        if normalized in ("tree", "дерево", "деревоподібна"):
            return "tree"
        raise ValueError(
            "Топологія має бути 'star'/'зірка', 'ring'/'кільце', "
            "'bus'/'шина' або 'tree'/'дерево'."
        )

    def _parse_txt_file(self, path):
        data = {}
        with path.open("r", encoding="utf-8-sig") as file:
            for line_number, line in enumerate(file, start=1):
                stripped = line.strip()
                if not stripped or stripped.startswith("#"):
                    continue

                if "=" in stripped:
                    key, value = stripped.split("=", 1)
                elif ":" in stripped:
                    key, value = stripped.split(":", 1)
                else:
                    raise ValueError(f"Рядок {line_number}: очікується формат 'ключ=значення'.")

                field = self._normalize_import_key(key)
                if field:
                    data[field] = value.strip()

        return data

    def _parse_csv_file(self, path):
        with path.open("r", encoding="utf-8-sig", newline="") as file:
            rows = [row for row in csv.reader(file) if any(cell.strip() for cell in row)]

        if not rows:
            return {}

        if [cell.strip().lower() for cell in rows[0][:3]] == ["section", "key", "value"]:
            data = {}
            for row in rows[1:]:
                if len(row) >= 3 and row[0].strip().lower() == "input":
                    field = self._normalize_import_key(row[1])
                    if field:
                        data[field] = row[2].strip()
            return data

        headers = [self._normalize_import_key(cell) for cell in rows[0]]
        if any(headers) and len(rows) > 1:
            data = {}
            for index, field in enumerate(headers):
                if field and index < len(rows[1]):
                    data[field] = rows[1][index].strip()
            return data

        data = {}
        for line_number, row in enumerate(rows, start=1):
            if len(row) < 2:
                raise ValueError(f"Рядок {line_number}: очікується формат 'ключ,значення'.")
            field = self._normalize_import_key(row[0])
            if field:
                data[field] = row[1].strip()
        return data

    def _apply_imported_data(self, data):
        if not data:
            raise ValueError("Файл не містить відомих полів для імпорту.")

        previous = {
            "topology": self.topology_var.get(),
            "n": self.n_var.get(),
            "pv": self.pv_var.get(),
            "pk": self.pk_var.get(),
            "pc": self.pc_var.get(),
            "experiments": self.experiments_var.get(),
        }

        if "topology" in data:
            self.topology_var.set(self._normalize_topology_value(data["topology"]))
        if "n" in data:
            self.n_var.set(data["n"])
        if "pv" in data:
            self.pv_var.set(data["pv"])
        if "pk" in data:
            self.pk_var.set(data["pk"])
        if "pc" in data:
            self.pc_var.set(data["pc"])
        if "experiments" in data:
            self.experiments_var.set(data["experiments"])

        self._update_center_state()
        try:
            self._read_inputs(need_experiments=True)
        except ValueError:
            self.topology_var.set(previous["topology"])
            self.n_var.set(previous["n"])
            self.pv_var.set(previous["pv"])
            self.pk_var.set(previous["pk"])
            self.pc_var.set(previous["pc"])
            self.experiments_var.set(previous["experiments"])
            self._update_center_state()
            raise

    def import_from_file(self):
        path = filedialog.askopenfilename(
            title="Імпорт вхідних даних",
            filetypes=(
                ("Текстові та CSV файли", "*.txt *.csv"),
                ("Текстові файли", "*.txt"),
                ("CSV файли", "*.csv"),
                ("Усі файли", "*.*"),
            ),
        )
        if not path:
            return

        path = Path(path)
        try:
            if path.suffix.lower() == ".txt":
                data = self._parse_txt_file(path)
            elif path.suffix.lower() == ".csv":
                data = self._parse_csv_file(path)
            else:
                raise ValueError("Підтримуються тільки файли .txt та .csv.")

            self._apply_imported_data(data)
        except (OSError, ValueError, csv.Error) as error:
            self._show_error(error)
            return

        self._set_result(
            "Дані імпортовано з файлу:\n"
            f"{path.name}\n\n"
            "Підтримані поля: topology, n, pv, pk, pc, experiments."
        )

    def _clear_table(self):
        for row in self.table.get_children():
            self.table.delete(row)

    def _collect_export_data(self):
        inputs = {
            "topology": TOPOLOGY_LABELS[self.topology_var.get()].lower(),
            "n": self.n_var.get(),
            "pv": self.pv_var.get(),
            "pk": self.pk_var.get(),
            "pc": self.pc_var.get(),
            "experiments": self.experiments_var.get(),
        }
        table_rows = [self.table.item(row, "values") for row in self.table.get_children()]
        return inputs, self.result_label.cget("text"), table_rows

    def export_to_txt(self):
        path = filedialog.asksaveasfilename(
            title="Експорт у TXT",
            defaultextension=".txt",
            filetypes=(("Текстові файли", "*.txt"), ("Усі файли", "*.*")),
        )
        if not path:
            return

        inputs, result, table_rows = self._collect_export_data()
        try:
            with Path(path).open("w", encoding="utf-8") as file:
                file.write("Вхідні дані\n")
                for key, value in inputs.items():
                    file.write(f"{key}={value}\n")

                file.write("\nРезультат\n")
                file.write(f"{result}\n")

                if table_rows:
                    file.write("\nТаблиця\n")
                    file.write("Вузлів\tЗірка\tКільце\tШина\tДерево\n")
                    for row in table_rows:
                        file.write("\t".join(str(value) for value in row) + "\n")
        except OSError as error:
            self._show_error(error)
            return

        self._set_result(f"Дані експортовано у TXT файл:\n{Path(path).name}")

    def export_to_csv(self):
        path = filedialog.asksaveasfilename(
            title="Експорт у CSV",
            defaultextension=".csv",
            filetypes=(("CSV файли", "*.csv"), ("Усі файли", "*.*")),
        )
        if not path:
            return

        inputs, result, table_rows = self._collect_export_data()
        try:
            with Path(path).open("w", encoding="utf-8-sig", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(("section", "key", "value"))
                for key, value in inputs.items():
                    writer.writerow(("input", key, value))

                writer.writerow(())
                writer.writerow(("result", "text", result))

                if table_rows:
                    writer.writerow(())
                    writer.writerow(("table", "nodes", "star", "ring", "bus", "tree"))
                    for row in table_rows:
                        writer.writerow(("table", *row))
        except (OSError, csv.Error) as error:
            self._show_error(error)
            return

        self._set_result(f"Дані експортовано у CSV файл:\n{Path(path).name}")

    def calculate_one(self):
        try:
            n, pv, pk, pc = self._read_inputs()
        except ValueError as error:
            self._show_error(error)
            return

        topology = self.topology_var.get()
        result = self._calculate_reliability(topology, n, pv, pk, pc)
        self._set_result(f"Надійність мережі '{TOPOLOGY_LABELS[topology].lower()}': {result:.4f}")

    def compare(self):
        try:
            n, pv, pk, pc = self._read_inputs()
        except ValueError as error:
            self._show_error(error)
            return

        results = {
            topology: self._calculate_reliability(topology, n, pv, pk, pc)
            for topology in TOPOLOGY_LABELS
        }
        best_value = max(results.values())
        winners = [
            TOPOLOGY_LABELS[topology].lower()
            for topology, value in results.items()
            if value == best_value
        ]

        if len(winners) == 1:
            winner = f"Більш надійною є топологія '{winners[0]}'."
        else:
            winner = "Найкращий результат мають топології: " + ", ".join(winners) + "."

        lines = ["Порівняння топологій:"]
        for topology, value in results.items():
            lines.append(f"{TOPOLOGY_LABELS[topology]}: {value:.4f}")
        lines.append(winner)

        self._set_result("\n".join(lines))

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
            bus = reliability_bus(n, pv, pk)
            tree = reliability_tree(n, pv, pk)
            self.table.insert(
                "",
                "end",
                values=(n, f"{star:.4f}", f"{ring:.4f}", f"{bus:.4f}", f"{tree:.4f}"),
            )

        self._set_result("Таблицю залежності надійності від кількості вузлів побудовано.")

    def simulate(self):
        try:
            n, pv, pk, pc, experiments = self._read_inputs(need_experiments=True)
        except ValueError as error:
            self._show_error(error)
            return

        lines = ["Результати моделювання:"]
        for topology in TOPOLOGY_LABELS:
            formula = self._calculate_reliability(topology, n, pv, pk, pc)
            simulation = self._simulate_reliability(topology, n, pv, pk, pc, experiments)
            lines.append(f"{TOPOLOGY_LABELS[topology]} за формулою: {formula:.4f}")
            lines.append(f"{TOPOLOGY_LABELS[topology]} Монте-Карло: {simulation:.4f}")

        self._set_result("\n".join(lines))

    def clear_results(self):
        self._set_result("Введіть дані та натисніть потрібну дію.")
        self._clear_table()


if __name__ == "__main__":
    app = ReliabilityApp()
    app.mainloop()
