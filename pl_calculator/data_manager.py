"""
Менеджер даних для роботи з JSON файлами.
"""

import json
from pathlib import Path
from datetime import date, datetime
from typing import Optional

from pl_calculator.models import (
    PromoSchedule,
    SalesRecord,
    ClientFinance,
    CostStandard,
    Product,
    Settings,
)


class DataManager:
    """Менеджер завантаження та збереження даних."""
    
    DEFAULT_SETTINGS = Settings()
    
    def __init__(self, data_path: str | Path = "data.json"):
        self.data_path = Path(data_path)
        self._raw_data: dict = {}
        self._settings = self.DEFAULT_SETTINGS
        self._promo_schedule: list[PromoSchedule] = []
        self._sales_history: list[SalesRecord] = []
        self._client_finances: list[ClientFinance] = []
        self._cost_standards: list[CostStandard] = []
        self._products: list[Product] = []
        
        self._load_data()
    
    def _parse_date(self, date_str: str) -> date:
        """Парсинг дати з рядка."""
        return datetime.strptime(date_str, "%Y-%m-%d").date()
    
    def _format_date(self, d: date) -> str:
        """Форматування дати в рядок."""
        return d.strftime("%Y-%m-%d")
    
    def _load_data(self) -> None:
        """Завантаження даних з JSON файлу."""
        if not self.data_path.exists():
            return
        
        try:
            with open(self.data_path, "r", encoding="utf-8") as f:
                self._raw_data = json.load(f)
        except (json.JSONDecodeError, IOError):
            return
        
        # Settings
        if settings := self._raw_data.get("settings"):
            self._settings = Settings(
                variable_cost_coeff=settings.get("variable_cost_coeff", 0.155),
                etalon_shift_days=settings.get("etalon_shift_days", 32),
            )
        
        # Promo schedule
        for item in self._raw_data.get("promo_schedule", []):
            self._promo_schedule.append(PromoSchedule(
                network=item["network"],
                product=item["product"],
                start_date=self._parse_date(item["start_date"]),
                end_date=self._parse_date(item["end_date"]),
                discount_pct=item.get("discount_pct", 0),
                activation_cost=item.get("activation_cost", 0),
            ))
        
        # Sales history
        for item in self._raw_data.get("sales_history", []):
            self._sales_history.append(SalesRecord(
                date=self._parse_date(item["date"]),
                product=item["product"],
                network=item.get("network", ""),
                sales_units=item.get("sales_units", 0),
                sales_uah=item.get("sales_uah", 0),
                margin_pct=item.get("margin_pct", 0),
            ))
        
        # Client finances
        for item in self._raw_data.get("client_finances", []):
            self._client_finances.append(ClientFinance(
                network=item["network"],
                bonus_pct=item.get("bonus_pct", 0),
                return_plan_pct=item.get("return_plan_pct", 0),
                return_fact_pct=item.get("return_fact_pct", 0),
                compensation_pct=item.get("compensation_pct", 0),
            ))
        
        # Cost standards
        for item in self._raw_data.get("cost_standards", []):
            self._cost_standards.append(CostStandard(
                product=item["product"],
                chef_salary=item.get("chef_salary", 0),
                variable_coeff=item.get("variable_coeff", self._settings.variable_cost_coeff),
                retail_price=item.get("retail_price", 0),
                cost_price=item.get("cost_price", 0),
            ))
        
        # Products
        for item in self._raw_data.get("product_catalog", []):
            self._products.append(Product(
                name=item["product"],
                group=item.get("group", ""),
            ))
    
    def save(self) -> None:
        """Збереження даних у JSON файл."""
        data = {
            "settings": {
                "variable_cost_coeff": self._settings.variable_cost_coeff,
                "etalon_shift_days": self._settings.etalon_shift_days,
            },
            "promo_schedule": [
                {
                    "network": p.network,
                    "product": p.product,
                    "start_date": self._format_date(p.start_date),
                    "end_date": self._format_date(p.end_date),
                    "discount_pct": p.discount_pct,
                    "activation_cost": p.activation_cost,
                }
                for p in self._promo_schedule
            ],
            "sales_history": [
                {
                    "date": self._format_date(s.date),
                    "product": s.product,
                    "network": s.network,
                    "sales_units": s.sales_units,
                    "sales_uah": s.sales_uah,
                    "margin_pct": s.margin_pct,
                }
                for s in self._sales_history
            ],
            "client_finances": [
                {
                    "network": c.network,
                    "bonus_pct": c.bonus_pct,
                    "return_plan_pct": c.return_plan_pct,
                    "return_fact_pct": c.return_fact_pct,
                    "compensation_pct": c.compensation_pct,
                }
                for c in self._client_finances
            ],
            "cost_standards": [
                {
                    "product": c.product,
                    "chef_salary": c.chef_salary,
                    "variable_coeff": c.variable_coeff,
                    "retail_price": c.retail_price,
                    "cost_price": c.cost_price,
                }
                for c in self._cost_standards
            ],
            "product_catalog": [
                {"product": p.name, "group": p.group}
                for p in self._products
            ],
        }
        
        with open(self.data_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    @property
    def settings(self) -> Settings:
        return self._settings
    
    @settings.setter
    def settings(self, value: Settings) -> None:
        self._settings = value
    
    def get_networks(self) -> list[str]:
        """Отримати унікальний список мереж."""
        networks = {c.network for c in self._client_finances}
        networks.update(p.network for p in self._promo_schedule)
        return sorted(networks)
    
    def get_products(self) -> list[str]:
        """Отримати унікальний список продуктів."""
        products = {p.name for p in self._products}
        products.update(s.product for s in self._sales_history)
        return sorted(products)
    
    def get_product_group(self, product: str) -> str:
        """Отримати групу товару."""
        for p in self._products:
            if p.name == product:
                return p.group
        return "Невідома група"
    
    def get_client_finance(self, network: str) -> ClientFinance:
        """Отримати фінансові умови мережі."""
        for c in self._client_finances:
            if c.network == network:
                return c
        return ClientFinance(network=network)
    
    def get_cost_standard(self, product: str) -> CostStandard:
        """Отримати норматив витрат для продукту."""
        for c in self._cost_standards:
            if c.product == product:
                return c
        return CostStandard(product=product, variable_coeff=self._settings.variable_cost_coeff)
    
    def get_sales_history(
        self, 
        product: str, 
        start_date: date, 
        end_date: date,
        network: Optional[str] = None,
    ) -> list[SalesRecord]:
        """Отримати історію продажів за період."""
        result = []
        for s in self._sales_history:
            if s.product == product and start_date <= s.date <= end_date:
                if network is None or s.network == network:
                    result.append(s)
        return result
    
    def get_similar_product_stats(self, product: str) -> dict:
        """Отримати середню статистику схожих продуктів (з тієї ж групи)."""
        group = self.get_product_group(product)
        group_products = [p.name for p in self._products if p.group == group and p.name != product]
        
        if not group_products:
            return {"avg_sales_units": 100, "avg_sales_uah": 5000, "avg_margin": 35.0}
        
        total_units = total_uah = total_margin = count = 0
        for s in self._sales_history:
            if s.product in group_products:
                total_units += s.sales_units
                total_uah += s.sales_uah
                total_margin += s.margin_pct
                count += 1
        
        if count == 0:
            return {"avg_sales_units": 100, "avg_sales_uah": 5000, "avg_margin": 35.0}
        
        return {
            "avg_sales_units": round(total_units / count, 2),
            "avg_sales_uah": round(total_uah / count, 2),
            "avg_margin": round(total_margin / count, 2),
        }
    
    def check_promo_frequency(self, product: str, promo_start: date) -> tuple[bool, Optional[str]]:
        """Перевірити частоту акцій для групи товару (мінімум 60 днів)."""
        group = self.get_product_group(product)
        min_gap_days = 60
        
        for promo in self._promo_schedule:
            if self.get_product_group(promo.product) == group:
                gap = (promo_start - promo.end_date).days
                if 0 < gap < min_gap_days:
                    return False, f"Група '{group}' була в акції {gap} днів тому (мін. {min_gap_days} днів)"
        return True, None
    
    def add_cost_standard(self, cost: CostStandard) -> None:
        """Додати норматив витрат."""
        self._cost_standards.append(cost)
    
    @property
    def cost_standards(self) -> list[CostStandard]:
        return self._cost_standards
