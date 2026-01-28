"""
Головне вікно застосунку PyQt6.
"""

from datetime import date, datetime
from typing import Optional

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QTabWidget, QLabel, QLineEdit, QComboBox, QPushButton,
    QRadioButton, QButtonGroup, QCheckBox, QGroupBox,
    QTableWidget, QTableWidgetItem, QTextEdit, QMessageBox,
    QDialog, QDialogButtonBox, QFileDialog, QSpinBox, QDoubleSpinBox,
    QHeaderView, QSizePolicy,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor

from pl_calculator.data_manager import DataManager
from pl_calculator.calculator import PLCalculator, CalculationMode
from pl_calculator.models import EtalonMetrics, CostStandard, PLResult


class MainWindow(QMainWindow):
    """Головне вікно калькулятора PL."""
    
    def __init__(self, data_path: str = "data.json"):
        super().__init__()
        
        self.dm = DataManager(data_path)
        self.calc = PLCalculator(self.dm)
        self.current_result: Optional[PLResult] = None
        
        self._setup_ui()
    
    def _setup_ui(self) -> None:
        """Налаштування інтерфейсу."""
        self.setWindowTitle("Калькулятор PL кондитерських акцій")
        self.setMinimumSize(1024, 768)
        self.resize(1100, 850)
        
        # Головний шрифт
        font = QFont("Noto Sans", 11)
        self.setFont(font)
        
        # Центральний віджет
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Вкладки
        self.tabs = QTabWidget()
        self.tabs.setFont(QFont("Noto Sans", 12))
        layout.addWidget(self.tabs)
        
        self._create_calculation_tab()
        self._create_references_tab()
        self._create_settings_tab()
        self._create_results_tab()
        self._create_help_tab()
    
    def _create_calculation_tab(self) -> None:
        """Вкладка розрахунку."""
        tab = QWidget()
        self.tabs.addTab(tab, "📊 Розрахунок")
        layout = QVBoxLayout(tab)
        
        # Режим розрахунку
        mode_group = QGroupBox("Режим розрахунку")
        mode_layout = QHBoxLayout(mode_group)
        
        self.mode_group = QButtonGroup()
        self.plan_radio = QRadioButton("План")
        self.fact_radio = QRadioButton("Факт")
        self.plan_radio.setChecked(True)
        self.mode_group.addButton(self.plan_radio, 0)
        self.mode_group.addButton(self.fact_radio, 1)
        mode_layout.addWidget(self.plan_radio)
        mode_layout.addWidget(self.fact_radio)
        mode_layout.addStretch()
        layout.addWidget(mode_group)
        
        self.mode_group.buttonClicked.connect(self._on_mode_changed)
        
        # Параметри акції
        params_group = QGroupBox("Параметри акції")
        params_layout = QGridLayout(params_group)
        
        row = 0
        # Мережа
        params_layout.addWidget(QLabel("Мережа:"), row, 0)
        self.network_combo = QComboBox()
        self.network_combo.addItems(self.dm.get_networks())
        self.network_combo.setEditable(True)
        self.network_combo.setMinimumWidth(300)
        params_layout.addWidget(self.network_combo, row, 1)
        
        row += 1
        # Продукт
        params_layout.addWidget(QLabel("Продукт:"), row, 0)
        self.product_combo = QComboBox()
        self.product_combo.addItems(self.dm.get_products())
        self.product_combo.setEditable(True)
        self.product_combo.setMinimumWidth(300)
        params_layout.addWidget(self.product_combo, row, 1)
        
        row += 1
        # Дата початку
        params_layout.addWidget(QLabel("Дата початку (РРРР-ММ-ДД):"), row, 0)
        self.start_date_edit = QLineEdit(date.today().strftime("%Y-%m-%d"))
        params_layout.addWidget(self.start_date_edit, row, 1)
        
        row += 1
        # Дата кінця
        params_layout.addWidget(QLabel("Дата кінця (РРРР-ММ-ДД):"), row, 0)
        end_date = date.today().replace(day=date.today().day + 14) if date.today().day <= 14 else date.today()
        self.end_date_edit = QLineEdit(end_date.strftime("%Y-%m-%d"))
        params_layout.addWidget(self.end_date_edit, row, 1)
        
        row += 1
        # Знижка
        params_layout.addWidget(QLabel("Знижка (%):"), row, 0)
        self.discount_spin = QDoubleSpinBox()
        self.discount_spin.setRange(0, 100)
        self.discount_spin.setValue(15.0)
        self.discount_spin.setSingleStep(1)
        params_layout.addWidget(self.discount_spin, row, 1)
        
        # Чекбокс компенсації
        self.compensation_check = QCheckBox("Знижка компенсацією")
        params_layout.addWidget(self.compensation_check, row, 2)
        
        row += 1
        # Вартість активації
        params_layout.addWidget(QLabel("Вартість активації (грн):"), row, 0)
        self.activation_spin = QDoubleSpinBox()
        self.activation_spin.setRange(0, 1000000)
        self.activation_spin.setValue(0)
        params_layout.addWidget(self.activation_spin, row, 1)
        
        row += 1
        # Коефіцієнт зростання
        params_layout.addWidget(QLabel("Коефіцієнт зростання:"), row, 0)
        self.growth_spin = QDoubleSpinBox()
        self.growth_spin.setRange(0.1, 20)
        self.growth_spin.setValue(1.5)
        self.growth_spin.setSingleStep(0.1)
        params_layout.addWidget(self.growth_spin, row, 1)
        
        row += 1
        # Коефіцієнт сезонності
        params_layout.addWidget(QLabel("Коефіцієнт сезонності:"), row, 0)
        self.seasonality_spin = QDoubleSpinBox()
        self.seasonality_spin.setRange(0.1, 5)
        self.seasonality_spin.setValue(1.0)
        self.seasonality_spin.setSingleStep(0.05)
        params_layout.addWidget(self.seasonality_spin, row, 1)
        params_layout.addWidget(QLabel("(відношення акційного/еталонного місяця)"), row, 2)
        
        layout.addWidget(params_group)
        
        # Фактичні дані (для режиму Факт)
        self.fact_group = QGroupBox("Фактичні дані")
        fact_layout = QGridLayout(self.fact_group)
        
        fact_layout.addWidget(QLabel("Продажі (шт):"), 0, 0)
        self.fact_units_spin = QSpinBox()
        self.fact_units_spin.setRange(0, 10000000)
        fact_layout.addWidget(self.fact_units_spin, 0, 1)
        
        fact_layout.addWidget(QLabel("Продажі (грн):"), 0, 2)
        self.fact_uah_spin = QDoubleSpinBox()
        self.fact_uah_spin.setRange(0, 100000000)
        self.fact_uah_spin.setDecimals(2)
        fact_layout.addWidget(self.fact_uah_spin, 0, 3)
        
        fact_layout.addWidget(QLabel("Маржа (%):"), 1, 0)
        self.fact_margin_spin = QDoubleSpinBox()
        self.fact_margin_spin.setRange(0, 100)
        self.fact_margin_spin.setValue(35.0)
        fact_layout.addWidget(self.fact_margin_spin, 1, 1)
        
        self.fact_group.setVisible(False)
        layout.addWidget(self.fact_group)
        
        # Кнопки
        btn_layout = QHBoxLayout()
        
        calc_btn = QPushButton("🔢 Розрахувати PL")
        calc_btn.setFont(QFont("Noto Sans", 12, QFont.Weight.Bold))
        calc_btn.clicked.connect(self._calculate)
        btn_layout.addWidget(calc_btn)
        
        load_btn = QPushButton("📂 Завантажити дані")
        load_btn.clicked.connect(self._load_data_file)
        btn_layout.addWidget(load_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        layout.addStretch()
    
    def _create_references_tab(self) -> None:
        """Вкладка довідників."""
        tab = QWidget()
        self.tabs.addTab(tab, "📁 Довідники")
        layout = QVBoxLayout(tab)
        
        # Вибір довідника
        selector_layout = QHBoxLayout()
        selector_layout.addWidget(QLabel("Довідник:"))
        self.ref_selector = QComboBox()
        self.ref_selector.addItems([
            "Мережі (client_finances)",
            "Продукти (product_catalog)",
            "Нормативи витрат (cost_standards)",
            "Історія продажів (sales_history)",
        ])
        self.ref_selector.currentIndexChanged.connect(self._on_ref_selector_changed)
        selector_layout.addWidget(self.ref_selector)
        selector_layout.addStretch()
        layout.addLayout(selector_layout)
        
        # Таблиця довідника
        self.ref_table = QTableWidget()
        self.ref_table.setMinimumHeight(350)
        self.ref_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.ref_table)
        
        # Кнопки
        btn_layout = QHBoxLayout()
        
        import_btn = QPushButton("📥 Імпорт")
        import_btn.clicked.connect(self._import_csv)
        btn_layout.addWidget(import_btn)
        
        export_btn = QPushButton("📤 Експорт CSV")
        export_btn.clicked.connect(self._export_csv)
        btn_layout.addWidget(export_btn)
        
        add_row_btn = QPushButton("➕ Додати рядок")
        add_row_btn.clicked.connect(self._add_ref_row)
        btn_layout.addWidget(add_row_btn)
        
        del_row_btn = QPushButton("🗑️ Видалити рядок")
        del_row_btn.clicked.connect(self._delete_ref_row)
        btn_layout.addWidget(del_row_btn)
        
        save_ref_btn = QPushButton("💾 Зберегти зміни")
        save_ref_btn.clicked.connect(self._save_references)
        btn_layout.addWidget(save_ref_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        # Ініціалізація таблиці
        self._on_ref_selector_changed()
    
    def _on_ref_selector_changed(self) -> None:
        """Оновлення таблиці при зміні довідника."""
        idx = self.ref_selector.currentIndex()
        
        if idx == 0:  # Мережі
            self._load_networks_table()
        elif idx == 1:  # Продукти
            self._load_products_table()
        elif idx == 2:  # Нормативи
            self._load_costs_ref_table()
        elif idx == 3:  # Історія продажів
            self._load_history_table()
    
    def _load_networks_table(self) -> None:
        """Завантаження таблиці мереж."""
        headers = ["Мережа", "Бонус %", "Повернення план %", "Повернення факт %", "Компенсація %"]
        self.ref_table.setColumnCount(len(headers))
        self.ref_table.setHorizontalHeaderLabels(headers)
        
        from pl_calculator.data_manager import DataManager
        finances = self.dm._client_finances
        self.ref_table.setRowCount(len(finances))
        
        for i, f in enumerate(finances):
            self.ref_table.setItem(i, 0, QTableWidgetItem(f.network))
            self.ref_table.setItem(i, 1, QTableWidgetItem(str(f.bonus_pct)))
            self.ref_table.setItem(i, 2, QTableWidgetItem(str(f.return_plan_pct)))
            self.ref_table.setItem(i, 3, QTableWidgetItem(str(f.return_fact_pct)))
            self.ref_table.setItem(i, 4, QTableWidgetItem(str(f.compensation_pct)))
    
    def _load_products_table(self) -> None:
        """Завантаження таблиці продуктів."""
        headers = ["Продукт", "Група"]
        self.ref_table.setColumnCount(len(headers))
        self.ref_table.setHorizontalHeaderLabels(headers)
        
        products = self.dm._products
        self.ref_table.setRowCount(len(products))
        
        for i, p in enumerate(products):
            self.ref_table.setItem(i, 0, QTableWidgetItem(p.name))
            self.ref_table.setItem(i, 1, QTableWidgetItem(p.group))
    
    def _load_costs_ref_table(self) -> None:
        """Завантаження таблиці нормативів."""
        headers = ["Продукт", "ЗП кондитера", "Коеф. змінних", "Ціна роздріб", "Собівартість"]
        self.ref_table.setColumnCount(len(headers))
        self.ref_table.setHorizontalHeaderLabels(headers)
        
        costs = self.dm._cost_standards
        self.ref_table.setRowCount(len(costs))
        
        for i, c in enumerate(costs):
            self.ref_table.setItem(i, 0, QTableWidgetItem(c.product))
            self.ref_table.setItem(i, 1, QTableWidgetItem(str(c.chef_salary)))
            self.ref_table.setItem(i, 2, QTableWidgetItem(str(c.variable_coeff)))
            self.ref_table.setItem(i, 3, QTableWidgetItem(str(c.retail_price)))
            self.ref_table.setItem(i, 4, QTableWidgetItem(str(c.cost_price)))
    
    def _load_history_table(self) -> None:
        """Завантаження таблиці історії продажів."""
        headers = ["Дата", "Продукт", "Мережа", "Продажі шт", "Продажі грн", "Маржа %"]
        self.ref_table.setColumnCount(len(headers))
        self.ref_table.setHorizontalHeaderLabels(headers)
        
        history = self.dm._sales_history
        self.ref_table.setRowCount(len(history))
        
        for i, s in enumerate(history):
            self.ref_table.setItem(i, 0, QTableWidgetItem(str(s.date)))
            self.ref_table.setItem(i, 1, QTableWidgetItem(s.product))
            self.ref_table.setItem(i, 2, QTableWidgetItem(s.network))
            self.ref_table.setItem(i, 3, QTableWidgetItem(str(s.sales_units)))
            self.ref_table.setItem(i, 4, QTableWidgetItem(str(s.sales_uah)))
            self.ref_table.setItem(i, 5, QTableWidgetItem(str(s.margin_pct)))
    
    def _add_ref_row(self) -> None:
        """Додавання рядка в таблицю."""
        row = self.ref_table.rowCount()
        self.ref_table.insertRow(row)
    
    def _delete_ref_row(self) -> None:
        """Видалення вибраного рядка."""
        row = self.ref_table.currentRow()
        if row >= 0:
            self.ref_table.removeRow(row)
    
    def _save_references(self) -> None:
        """Збереження змін у довідниках."""
        idx = self.ref_selector.currentIndex()
        
        try:
            if idx == 0:  # Мережі
                self._save_networks_from_table()
            elif idx == 1:  # Продукти
                self._save_products_from_table()
            elif idx == 2:  # Нормативи
                self._save_costs_from_table()
            elif idx == 3:  # Історія
                self._save_history_from_table()
            
            self.dm.save()
            self._refresh_combos()
            QMessageBox.information(self, "Успіх", "Довідник збережено!")
        except Exception as e:
            QMessageBox.critical(self, "Помилка", f"Помилка збереження: {e}")
    
    def _save_networks_from_table(self) -> None:
        """Збереження мереж з таблиці."""
        from pl_calculator.models import ClientFinance
        self.dm._client_finances.clear()
        
        for row in range(self.ref_table.rowCount()):
            network = self.ref_table.item(row, 0)
            if network and network.text().strip():
                self.dm._client_finances.append(ClientFinance(
                    network=network.text().strip(),
                    bonus_pct=float(self.ref_table.item(row, 1).text() or 0),
                    return_plan_pct=float(self.ref_table.item(row, 2).text() or 0),
                    return_fact_pct=float(self.ref_table.item(row, 3).text() or 0),
                    compensation_pct=float(self.ref_table.item(row, 4).text() or 0),
                ))
    
    def _save_products_from_table(self) -> None:
        """Збереження продуктів з таблиці."""
        from pl_calculator.models import Product
        self.dm._products.clear()
        
        for row in range(self.ref_table.rowCount()):
            name = self.ref_table.item(row, 0)
            group = self.ref_table.item(row, 1)
            if name and name.text().strip():
                self.dm._products.append(Product(
                    name=name.text().strip(),
                    group=group.text().strip() if group else "",
                ))
    
    def _save_costs_from_table(self) -> None:
        """Збереження нормативів з таблиці."""
        self.dm._cost_standards.clear()
        
        for row in range(self.ref_table.rowCount()):
            product = self.ref_table.item(row, 0)
            if product and product.text().strip():
                self.dm._cost_standards.append(CostStandard(
                    product=product.text().strip(),
                    chef_salary=float(self.ref_table.item(row, 1).text() or 0),
                    variable_coeff=float(self.ref_table.item(row, 2).text() or 0.155),
                    retail_price=float(self.ref_table.item(row, 3).text() or 0),
                    cost_price=float(self.ref_table.item(row, 4).text() or 0),
                ))
    
    def _save_history_from_table(self) -> None:
        """Збереження історії продажів з таблиці."""
        from pl_calculator.models import SalesRecord
        from datetime import datetime
        self.dm._sales_history.clear()
        
        for row in range(self.ref_table.rowCount()):
            date_item = self.ref_table.item(row, 0)
            product_item = self.ref_table.item(row, 1)
            if date_item and product_item and product_item.text().strip():
                date_str = date_item.text().strip()
                try:
                    d = datetime.strptime(date_str, "%Y-%m-%d").date()
                except ValueError:
                    continue
                
                self.dm._sales_history.append(SalesRecord(
                    date=d,
                    product=product_item.text().strip(),
                    network=self.ref_table.item(row, 2).text().strip() if self.ref_table.item(row, 2) else "",
                    sales_units=int(self.ref_table.item(row, 3).text() or 0),
                    sales_uah=float(self.ref_table.item(row, 4).text() or 0),
                    margin_pct=float(self.ref_table.item(row, 5).text() or 0),
                ))
    
    def _refresh_combos(self) -> None:
        """Оновлення випадаючих списків."""
        self.network_combo.clear()
        self.network_combo.addItems(self.dm.get_networks())
        self.product_combo.clear()
        self.product_combo.addItems(self.dm.get_products())
        self._refresh_costs_table()
    
    def _import_csv(self) -> None:
        """Імпорт з CSV/XLS/XLSX файлу."""
        path, _ = QFileDialog.getOpenFileName(
            self, 
            "Імпорт даних", 
            "", 
            "Excel/CSV (*.xlsx *.xls *.csv);;Excel (*.xlsx *.xls);;CSV (*.csv);;All Files (*)"
        )
        if not path:
            return
        
        try:
            rows = self._read_spreadsheet_file(path)
            
            if not rows:
                return
            
            # Перший рядок — заголовки
            headers = [str(h) for h in rows[0]]
            self.ref_table.setColumnCount(len(headers))
            self.ref_table.setHorizontalHeaderLabels(headers)
            self.ref_table.setRowCount(len(rows) - 1)
            
            for i, row in enumerate(rows[1:]):
                for j, val in enumerate(row):
                    self.ref_table.setItem(i, j, QTableWidgetItem(str(val)))
            
            ext = path.rsplit(".", 1)[-1].upper() if "." in path else "файлу"
            QMessageBox.information(self, "Успіх", f"Імпортовано {len(rows)-1} рядків з {ext}")
        except Exception as e:
            QMessageBox.critical(self, "Помилка", f"Помилка імпорту: {e}")
    
    def _export_csv(self) -> None:
        """Експорт у CSV файл."""
        path, _ = QFileDialog.getSaveFileName(
            self, "Експорт CSV", "", "CSV (*.csv)"
        )
        if not path:
            return
        
        try:
            import csv
            with open(path, "w", encoding="utf-8", newline="") as f:
                writer = csv.writer(f, delimiter=";")
                
                # Заголовки
                headers = []
                for col in range(self.ref_table.columnCount()):
                    headers.append(self.ref_table.horizontalHeaderItem(col).text())
                writer.writerow(headers)
                
                # Дані
                for row in range(self.ref_table.rowCount()):
                    row_data = []
                    for col in range(self.ref_table.columnCount()):
                        item = self.ref_table.item(row, col)
                        row_data.append(item.text() if item else "")
                    writer.writerow(row_data)
            
            QMessageBox.information(self, "Успіх", f"Експортовано у {path}")
        except Exception as e:
            QMessageBox.critical(self, "Помилка", f"Помилка експорту: {e}")
    
    def _create_settings_tab(self) -> None:
        """Вкладка налаштувань."""
        tab = QWidget()
        self.tabs.addTab(tab, "⚙️ Налаштування")
        layout = QVBoxLayout(tab)
        
        # Глобальні константи
        const_group = QGroupBox("Глобальні константи")
        const_layout = QGridLayout(const_group)
        
        const_layout.addWidget(QLabel("Коефіцієнт змінних витрат:"), 0, 0)
        self.var_coeff_spin = QDoubleSpinBox()
        self.var_coeff_spin.setRange(0, 1)
        self.var_coeff_spin.setDecimals(3)
        self.var_coeff_spin.setValue(self.dm.settings.variable_cost_coeff)
        const_layout.addWidget(self.var_coeff_spin, 0, 1)
        
        const_layout.addWidget(QLabel("Зміщення еталону (днів):"), 1, 0)
        self.shift_days_spin = QSpinBox()
        self.shift_days_spin.setRange(1, 365)
        self.shift_days_spin.setValue(self.dm.settings.etalon_shift_days)
        const_layout.addWidget(self.shift_days_spin, 1, 1)
        
        layout.addWidget(const_group)
        
        # Таблиця нормативів
        costs_group = QGroupBox("Нормативи витрат по продуктах")
        costs_layout = QVBoxLayout(costs_group)
        
        self.costs_table = QTableWidget()
        self.costs_table.setColumnCount(3)
        self.costs_table.setHorizontalHeaderLabels(["Продукт", "ЗП кондитера (грн)", "Коеф. змінних витрат"])
        header = self.costs_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.costs_table.setColumnWidth(1, 180)
        self.costs_table.setColumnWidth(2, 180)
        self.costs_table.setMinimumHeight(200)
        costs_layout.addWidget(self.costs_table)
        
        self._refresh_costs_table()
        
        layout.addWidget(costs_group)
        
        # Кнопки
        btn_layout = QHBoxLayout()
        
        save_btn = QPushButton("💾 Зберегти налаштування")
        save_btn.clicked.connect(self._save_settings)
        btn_layout.addWidget(save_btn)
        
        add_btn = QPushButton("➕ Додати норматив")
        add_btn.clicked.connect(self._add_cost_standard)
        btn_layout.addWidget(add_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        layout.addStretch()
        
        # OpenAI API ключ (внизу)
        api_group = QGroupBox()
        api_layout = QVBoxLayout(api_group)
        
        # Заголовок з посиланням на повну ширину
        header_row = QHBoxLayout()
        header_label = QLabel("🤖 <b>OpenAI інтеграція</b>")
        header_row.addWidget(header_label)
        header_row.addStretch()
        link_label = QLabel('<a href="https://platform.openai.com/api-keys">Отримати API ключ →</a>')
        link_label.setOpenExternalLinks(True)
        header_row.addWidget(link_label)
        api_layout.addLayout(header_row)
        
        # Рядок з полем вводу
        input_row = QHBoxLayout()
        input_row.addWidget(QLabel("API ключ:"))
        self.api_key_edit = QLineEdit()
        self.api_key_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.api_key_edit.setPlaceholderText("sk-...")
        input_row.addWidget(self.api_key_edit)
        api_layout.addLayout(input_row)
        
        layout.addWidget(api_group)
    
    def _create_results_tab(self) -> None:
        """Вкладка результатів."""
        tab = QWidget()
        self.tabs.addTab(tab, "📈 Результати")
        layout = QVBoxLayout(tab)
        
        # Таблиця результатів
        results_group = QGroupBox("Деталізація розрахунку")
        results_layout = QVBoxLayout(results_group)
        
        self.results_table = QTableWidget()
        self.results_table.setColumnCount(4)
        self.results_table.setHorizontalHeaderLabels(["Показник", "Еталон", "Акція", "Різниця"])
        self.results_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.results_table.setMinimumHeight(250)
        results_layout.addWidget(self.results_table)
        
        layout.addWidget(results_group)
        
        # Підсумок
        summary_group = QGroupBox("ПІДСУМОК")
        summary_layout = QVBoxLayout(summary_group)
        
        self.pl_uah_label = QLabel("PL: — грн")
        self.pl_uah_label.setFont(QFont("Noto Sans", 18, QFont.Weight.Bold))
        self.pl_uah_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        summary_layout.addWidget(self.pl_uah_label)
        
        self.pl_pct_label = QLabel("PL: — %")
        self.pl_pct_label.setFont(QFont("Noto Sans", 18, QFont.Weight.Bold))
        self.pl_pct_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        summary_layout.addWidget(self.pl_pct_label)
        
        layout.addWidget(summary_group)
        
        # Рекомендації (правила)
        rules_group = QGroupBox("📊 Рекомендації (правила)")
        rules_layout = QVBoxLayout(rules_group)
        
        self.rules_text = QTextEdit()
        self.rules_text.setReadOnly(True)
        self.rules_text.setFixedHeight(110)
        self.rules_text.setFont(QFont("Noto Sans Mono", 10))
        self.rules_text.setPlainText(
            "Правила аналізу:\n"
            "  • PL < 0%  — акція збиткова\n"
            "  • PL < 5%  — низька рентабельність\n"
            "  • PL ≥ 5%  — акція рентабельна\n"
            "  • Мін. 60 днів між акціями однієї групи"
        )
        rules_layout.addWidget(self.rules_text)
        
        self.recommendations_text = QTextEdit()
        self.recommendations_text.setReadOnly(True)
        self.recommendations_text.setFixedHeight(60)
        self.recommendations_text.setFont(QFont("Noto Sans Mono", 11))
        rules_layout.addWidget(self.recommendations_text)
        
        layout.addWidget(rules_group)
        
        # ШІ-аналіз (OpenAI)
        ai_group = QGroupBox("🤖 ШІ-аналіз OpenAI")
        ai_layout = QVBoxLayout(ai_group)
        
        # Кнопка аналізу
        btn_row = QHBoxLayout()
        self.ai_analyze_btn = QPushButton("🔮 Запустити ШІ-аналіз")
        self.ai_analyze_btn.clicked.connect(self._run_ai_analysis)
        btn_row.addWidget(self.ai_analyze_btn)
        btn_row.addWidget(QLabel("(API ключ — у вкладці Налаштування)"))
        btn_row.addStretch()
        ai_layout.addLayout(btn_row)
        
        self.ai_text = QTextEdit()
        self.ai_text.setReadOnly(True)
        self.ai_text.setMinimumHeight(120)
        self.ai_text.setFont(QFont("Noto Sans Mono", 11))
        self.ai_text.setPlaceholderText("Натисніть 'Запустити ШІ-аналіз' після розрахунку PL...")
        ai_layout.addWidget(self.ai_text)
        
        layout.addWidget(ai_group)
    
    def _create_help_tab(self) -> None:
        """Вкладка довідки."""
        tab = QWidget()
        self.tabs.addTab(tab, "❓ Довідка")
        layout = QVBoxLayout(tab)
        
        help_text = """
📚 ДОВІДКА ПО КАЛЬКУЛЯТОРУ PL

═══════════════════════════════════════════════════════════════

📌 ТЕРМІНИ:

• Еталон — період "спокою" до акції (без знижок). Використовується як база для порівняння.
• PL (Profit/Loss) — різниця між доходом від акції та доходом еталону з урахуванням 
  додаткових витрат на виробництво.

═══════════════════════════════════════════════════════════════

📐 ФОРМУЛИ:

1️⃣ Еталонний період:
   Зміщення на 32 дні назад від початку акції, тривалість = тривалості акції.

2️⃣ Чистий дохід еталону:
   Дохід_еталон = Продажі_грн × (Маржа% − Бонус% − Повернення%)

3️⃣ Планові продажі акції:
   Продажі_шт = Еталон_шт × Коефіцієнт_зростання × Коефіцієнт_сезонності
   Продажі_грн = Продажі_шт × (Ціна_еталон × (1 − Знижка%))

4️⃣ Додаткові витрати на зростання:
   Витрати = (Δ штук × ЗП_кондитера) + (Δ грн × Коеф_змінних_витрат)

5️⃣ Фінальний PL:
   ┌─────────────────────────────────────────────────────────┐
   │  PL = (Дохід_акції − Витрати_на_ріст) − Дохід_еталону   │
   └─────────────────────────────────────────────────────────┘

═══════════════════════════════════════════════════════════════

⚠️ ОСОБЛИВОСТІ:

• Новинки: Якщо немає історії продажів — введіть дані вручну.
• Знижка компенсацією: Віднімається безпосередньо від маржі.
• Частота акцій: Мінімум 60 днів між акціями однієї групи товарів.
"""
        
        help_edit = QTextEdit()
        help_edit.setPlainText(help_text)
        help_edit.setReadOnly(True)
        help_edit.setFont(QFont("Noto Sans Mono", 11))
        layout.addWidget(help_edit)
    
    def _on_mode_changed(self) -> None:
        """Обробка зміни режиму."""
        is_fact = self.fact_radio.isChecked()
        self.fact_group.setVisible(is_fact)
        self.growth_spin.setEnabled(not is_fact)
        self.seasonality_spin.setEnabled(not is_fact)
    
    def _refresh_costs_table(self) -> None:
        """Оновлення таблиці нормативів."""
        costs = self.dm.cost_standards
        self.costs_table.setRowCount(len(costs))
        
        for i, cost in enumerate(costs):
            self.costs_table.setItem(i, 0, QTableWidgetItem(cost.product))
            self.costs_table.setItem(i, 1, QTableWidgetItem(f"{cost.chef_salary:.2f}"))
            self.costs_table.setItem(i, 2, QTableWidgetItem(f"{cost.variable_coeff:.3f}"))
    
    def _save_settings(self) -> None:
        """Збереження налаштувань."""
        from pl_calculator.models import Settings
        
        self.dm.settings = Settings(
            variable_cost_coeff=self.var_coeff_spin.value(),
            etalon_shift_days=self.shift_days_spin.value(),
        )
        self.dm.save()
        QMessageBox.information(self, "Успіх", "Налаштування збережено!")
    
    def _add_cost_standard(self) -> None:
        """Додавання нормативу витрат."""
        dialog = QDialog(self)
        dialog.setWindowTitle("Додати норматив")
        dialog.setMinimumWidth(350)
        
        layout = QGridLayout(dialog)
        
        layout.addWidget(QLabel("Продукт:"), 0, 0)
        product_combo = QComboBox()
        product_combo.addItems(self.dm.get_products())
        product_combo.setEditable(True)
        layout.addWidget(product_combo, 0, 1)
        
        layout.addWidget(QLabel("ЗП кондитера (грн):"), 1, 0)
        salary_spin = QDoubleSpinBox()
        salary_spin.setRange(0, 1000)
        salary_spin.setValue(3.5)
        layout.addWidget(salary_spin, 1, 1)
        
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons, 2, 0, 1, 2)
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            cost = CostStandard(
                product=product_combo.currentText(),
                chef_salary=salary_spin.value(),
                variable_coeff=self.dm.settings.variable_cost_coeff,
            )
            self.dm.add_cost_standard(cost)
            self.dm.save()
            self._refresh_costs_table()
    
    def _load_data_file(self) -> None:
        """Завантаження даних з CSV/XLS/XLSX файлу."""
        path, _ = QFileDialog.getOpenFileName(
            self, 
            "Виберіть файл даних", 
            "", 
            "Excel/CSV (*.xlsx *.xls *.csv);;Excel (*.xlsx *.xls);;CSV (*.csv);;All Files (*)"
        )
        if not path:
            return
        
        try:
            rows = self._read_spreadsheet_file(path)
            
            if len(rows) < 2:
                QMessageBox.warning(self, "Увага", "Файл порожній або містить тільки заголовки")
                return
            
            # Визначаємо тип даних за заголовками
            headers = [str(h).lower().strip() for h in rows[0]]
            
            if "мережа" in headers or "network" in headers:
                self._import_data_rows(rows, "networks")
            elif "продукт" in headers and "група" in headers:
                self._import_data_rows(rows, "products")
            elif "зп кондитера" in headers or "chef_salary" in headers:
                self._import_data_rows(rows, "costs")
            elif "дата" in headers or "date" in headers:
                self._import_data_rows(rows, "history")
            else:
                QMessageBox.warning(
                    self, "Увага", 
                    "Не вдалося визначити тип даних.\n\n"
                    "Підтримувані формати:\n"
                    "• Мережі: Мережа | Бонус% | Повернення план% | ...\n"
                    "• Продукти: Продукт | Група\n"
                    "• Нормативи: Продукт | ЗП кондитера | Коеф. змінних | ...\n"
                    "• Історія: Дата | Продукт | Мережа | Продажі шт | ..."
                )
                return
            
            self._refresh_combos()
            
            # Визначаємо тип файлу для повідомлення
            ext = path.rsplit(".", 1)[-1].upper() if "." in path else "файлу"
            QMessageBox.information(self, "Успіх", f"Імпортовано {len(rows)-1} записів з {ext}")
            
        except Exception as e:
            QMessageBox.critical(self, "Помилка", f"Помилка імпорту: {e}")
    
    def _read_spreadsheet_file(self, path: str) -> list:
        """Читання даних з CSV/XLS/XLSX файлу."""
        ext = path.rsplit(".", 1)[-1].lower() if "." in path else ""
        
        if ext == "csv":
            return self._read_csv_file(path)
        elif ext in ("xls", "xlsx"):
            return self._read_excel_file(path)
        else:
            # Спробуємо як CSV
            try:
                return self._read_csv_file(path)
            except:
                return self._read_excel_file(path)
    
    def _read_csv_file(self, path: str) -> list:
        """Читання CSV файлу."""
        import csv
        
        # Спробуємо різні роздільники
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Визначаємо роздільник
        if ";" in content.split("\n")[0]:
            delimiter = ";"
        elif "\t" in content.split("\n")[0]:
            delimiter = "\t"
        else:
            delimiter = ","
        
        rows = []
        for line in content.strip().split("\n"):
            rows.append(line.split(delimiter))
        
        return rows
    
    def _read_excel_file(self, path: str) -> list:
        """Читання Excel файлу (xls/xlsx)."""
        from openpyxl import load_workbook
        
        wb = load_workbook(filename=path, read_only=True, data_only=True)
        ws = wb.active
        
        rows = []
        for row in ws.iter_rows(values_only=True):
            # Конвертуємо всі значення в строки, None -> ""
            rows.append([str(cell) if cell is not None else "" for cell in row])
        
        wb.close()
        return rows
    
    def _import_data_rows(self, rows: list, data_type: str) -> None:
        """Універсальний імпорт даних."""
        if data_type == "networks":
            self._import_networks_data(rows)
        elif data_type == "products":
            self._import_products_data(rows)
        elif data_type == "costs":
            self._import_costs_data(rows)
        elif data_type == "history":
            self._import_history_data(rows)
    
    def _import_networks_data(self, rows: list) -> None:
        """Імпорт мереж."""
        from pl_calculator.models import ClientFinance
        self.dm._client_finances.clear()
        
        for row in rows[1:]:
            if len(row) >= 5 and str(row[0]).strip():
                self.dm._client_finances.append(ClientFinance(
                    network=str(row[0]).strip(),
                    bonus_pct=float(row[1] or 0),
                    return_plan_pct=float(row[2] or 0),
                    return_fact_pct=float(row[3] or 0),
                    compensation_pct=float(row[4] or 0),
                ))
        self.dm.save()
    
    def _import_products_data(self, rows: list) -> None:
        """Імпорт продуктів."""
        from pl_calculator.models import Product
        self.dm._products.clear()
        
        for row in rows[1:]:
            if len(row) >= 1 and str(row[0]).strip():
                self.dm._products.append(Product(
                    name=str(row[0]).strip(),
                    group=str(row[1]).strip() if len(row) > 1 else "",
                ))
        self.dm.save()
    
    def _import_costs_data(self, rows: list) -> None:
        """Імпорт нормативів."""
        self.dm._cost_standards.clear()
        
        for row in rows[1:]:
            if len(row) >= 3 and str(row[0]).strip():
                self.dm._cost_standards.append(CostStandard(
                    product=str(row[0]).strip(),
                    chef_salary=float(row[1] or 0),
                    variable_coeff=float(row[2] or 0.155),
                    retail_price=float(row[3]) if len(row) > 3 else 0,
                    cost_price=float(row[4]) if len(row) > 4 else 0,
                ))
        self.dm.save()
    
    def _import_history_data(self, rows: list) -> None:
        """Імпорт історії продажів."""
        from pl_calculator.models import SalesRecord
        from datetime import datetime
        self.dm._sales_history.clear()
        
        for row in rows[1:]:
            if len(row) >= 6 and str(row[0]).strip():
                date_str = str(row[0]).strip()
                # Підтримка різних форматів дати
                for fmt in ("%Y-%m-%d", "%d.%m.%Y", "%d/%m/%Y"):
                    try:
                        d = datetime.strptime(date_str, fmt).date()
                        break
                    except ValueError:
                        continue
                else:
                    continue
                
                self.dm._sales_history.append(SalesRecord(
                    date=d,
                    product=str(row[1]).strip(),
                    network=str(row[2]).strip(),
                    sales_units=int(float(row[3] or 0)),
                    sales_uah=float(row[4] or 0),
                    margin_pct=float(row[5] or 0),
                ))
        self.dm.save()
    
    def _show_manual_input_dialog(self, product: str, similar_stats: dict) -> Optional[EtalonMetrics]:
        """Діалог для введення еталонних даних новинки."""
        dialog = QDialog(self)
        dialog.setWindowTitle("Новинка — введіть еталонні дані")
        dialog.setMinimumWidth(400)
        
        layout = QVBoxLayout(dialog)
        
        info_label = QLabel(f"Продукт '{product}' — новинка!")
        info_label.setFont(QFont("Noto Sans", 12, QFont.Weight.Bold))
        layout.addWidget(info_label)
        
        hint = (f"Підказка (середнє по групі): {similar_stats['avg_sales_units']:.0f} шт, "
                f"{similar_stats['avg_sales_uah']:.0f} грн, маржа {similar_stats['avg_margin']:.1f}%")
        layout.addWidget(QLabel(hint))
        
        form = QGridLayout()
        
        form.addWidget(QLabel("Продажі (шт):"), 0, 0)
        units_spin = QSpinBox()
        units_spin.setRange(0, 1000000)
        units_spin.setValue(int(similar_stats['avg_sales_units']))
        form.addWidget(units_spin, 0, 1)
        
        form.addWidget(QLabel("Продажі (грн):"), 1, 0)
        uah_spin = QDoubleSpinBox()
        uah_spin.setRange(0, 100000000)
        uah_spin.setValue(similar_stats['avg_sales_uah'])
        form.addWidget(uah_spin, 1, 1)
        
        form.addWidget(QLabel("Маржа (%):"), 2, 0)
        margin_spin = QDoubleSpinBox()
        margin_spin.setRange(0, 100)
        margin_spin.setValue(similar_stats['avg_margin'])
        form.addWidget(margin_spin, 2, 1)
        
        layout.addLayout(form)
        
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            units = units_spin.value()
            uah = uah_spin.value()
            margin = margin_spin.value()
            
            finance = self.dm.get_client_finance(self.network_combo.currentText())
            revenue_net = uah * (margin - finance.bonus_pct - finance.return_plan_pct) / 100
            price_per_unit = uah / units if units > 0 else 0
            
            return EtalonMetrics(
                sales_units=units,
                sales_uah=uah,
                margin_pct=margin,
                bonus_pct=finance.bonus_pct,
                return_pct=finance.return_plan_pct,
                revenue_net=round(revenue_net, 2),
                price_per_unit=round(price_per_unit, 2),
                is_new_product=True,
            )
        return None
    
    def _calculate(self) -> None:
        """Виконання розрахунку."""
        try:
            mode = CalculationMode.FACT if self.fact_radio.isChecked() else CalculationMode.PLAN
            network = self.network_combo.currentText()
            product = self.product_combo.currentText()
            
            promo_start = datetime.strptime(self.start_date_edit.text(), "%Y-%m-%d").date()
            promo_end = datetime.strptime(self.end_date_edit.text(), "%Y-%m-%d").date()
            
            result = self.calc.calculate_full(
                mode=mode,
                network=network,
                product=product,
                promo_start=promo_start,
                promo_end=promo_end,
                discount_pct=self.discount_spin.value(),
                activation_cost=self.activation_spin.value(),
                growth_coeff=self.growth_spin.value(),
                seasonality_coeff=self.seasonality_spin.value(),
                fact_sales_units=self.fact_units_spin.value(),
                fact_sales_uah=self.fact_uah_spin.value(),
                fact_margin_pct=self.fact_margin_spin.value(),
                discount_as_compensation=self.compensation_check.isChecked(),
            )
            
            if result.needs_manual_input:
                similar = self.dm.get_similar_product_stats(product)
                manual = self._show_manual_input_dialog(product, similar)
                if manual:
                    result = self.calc.calculate_full(
                        mode=mode,
                        network=network,
                        product=product,
                        promo_start=promo_start,
                        promo_end=promo_end,
                        discount_pct=self.discount_spin.value(),
                        activation_cost=self.activation_spin.value(),
                        growth_coeff=self.growth_spin.value(),
                        seasonality_coeff=self.seasonality_spin.value(),
                        fact_sales_units=self.fact_units_spin.value(),
                        fact_sales_uah=self.fact_uah_spin.value(),
                        fact_margin_pct=self.fact_margin_spin.value(),
                        discount_as_compensation=self.compensation_check.isChecked(),
                        manual_etalon=manual,
                    )
                else:
                    return
            
            self.current_result = result
            self._display_results(result)
            self.tabs.setCurrentIndex(3)  # Перейти на вкладку результатів
            
        except Exception as e:
            QMessageBox.critical(self, "Помилка", f"Помилка розрахунку: {e}")
    
    def _display_results(self, result: PLResult) -> None:
        """Відображення результатів."""
        etalon = result.etalon
        promo = result.promo
        extra = result.extra_costs
        
        rows = [
            ("Продажі (шт)", etalon.sales_units, promo.sales_units),
            ("Продажі (грн)", f"{etalon.sales_uah:.2f}", f"{promo.sales_uah:.2f}"),
            ("Маржа (%)", f"{etalon.margin_pct:.1f}", f"{promo.margin_pct:.1f}"),
            ("Бонус (%)", f"{etalon.bonus_pct:.1f}", f"{promo.bonus_pct:.1f}"),
            ("Повернення (%)", f"{etalon.return_pct:.1f}", f"{promo.return_pct:.1f}"),
            ("Чистий дохід (грн)", f"{etalon.revenue_net:.2f}", f"{promo.revenue_net:.2f}"),
            ("─" * 20, "─" * 10, "─" * 10),
            ("Дод. витрати ЗП (грн)", "—", f"{extra.salary_cost:.2f}"),
            ("Дод. витрати змінні (грн)", "—", f"{extra.variable_cost:.2f}"),
            ("Всього дод. витрат (грн)", "—", f"{extra.total:.2f}"),
        ]
        
        self.results_table.setRowCount(len(rows))
        for i, (metric, et_val, pr_val) in enumerate(rows):
            self.results_table.setItem(i, 0, QTableWidgetItem(str(metric)))
            self.results_table.setItem(i, 1, QTableWidgetItem(str(et_val)))
            self.results_table.setItem(i, 2, QTableWidgetItem(str(pr_val)))
            
            try:
                diff = float(str(pr_val).replace(",", "")) - float(str(et_val).replace(",", ""))
                diff_str = f"{diff:+.2f}"
            except (ValueError, TypeError):
                diff_str = "—"
            self.results_table.setItem(i, 3, QTableWidgetItem(diff_str))
        
        # Підсумок
        self.pl_uah_label.setText(f"PL: {result.pl_uah:,.2f} грн")
        self.pl_pct_label.setText(f"PL: {result.pl_pct:.2f} %")
        
        color = "#2e7d32" if result.pl_uah >= 0 else "#c62828"
        self.pl_uah_label.setStyleSheet(f"color: {color};")
        self.pl_pct_label.setStyleSheet(f"color: {color};")
        
        # Рекомендації (правила)
        self.recommendations_text.setPlainText("\n".join(result.recommendations))
        
        # Очистити ШІ-поле
        self.ai_text.clear()
        self.ai_text.setPlaceholderText("Натисніть 'Аналіз ШІ' для отримання рекомендацій...")
    
    def _run_ai_analysis(self) -> None:
        """Запуск ШІ-аналізу через OpenAI."""
        if not self.current_result:
            QMessageBox.warning(self, "Увага", "Спочатку виконайте розрахунок PL!")
            return
        
        self.ai_text.setPlainText("⏳ Аналіз ШІ... Зачекайте...")
        self.ai_analyze_btn.setEnabled(False)
        
        # Примусово оновити UI
        from PyQt6.QtWidgets import QApplication
        QApplication.processEvents()
        
        try:
            from pl_calculator.ai_service import AIService, get_history_summary
            
            api_key = self.api_key_edit.text().strip() or None
            ai = AIService(api_key=api_key)
            
            if not ai.is_available:
                self.ai_text.setPlainText(
                    "⚠️ API ключ не налаштовано.\n\n"
                    "Варіанти:\n"
                    "1. Введіть ключ у поле вище (sk-...)\n"
                    "2. Встановіть змінну: export OPENAI_API_KEY=sk-...\n\n"
                    "Отримати ключ: https://platform.openai.com/api-keys"
                )
                return
            
            # Отримати підсумок історії
            product = self.product_combo.currentText()
            network = self.network_combo.currentText()
            history = get_history_summary(self.dm, product, network)
            
            # Запуск аналізу
            analysis = ai.analyze_promo(
                result=self.current_result,
                product=product,
                network=network,
                history_summary=history,
            )
            
            self.ai_text.setPlainText(analysis.recommendation)
            
        except Exception as e:
            self.ai_text.setPlainText(f"❌ Помилка: {e}")
        finally:
            self.ai_analyze_btn.setEnabled(True)
