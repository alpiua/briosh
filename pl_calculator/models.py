"""
Моделі даних для калькулятора PL.
"""

from dataclasses import dataclass, field
from datetime import date
from typing import Optional
from enum import Enum


@dataclass
class PromoSchedule:
    """Графік акції."""
    network: str
    product: str
    start_date: date
    end_date: date
    discount_pct: float
    activation_cost: float = 0.0
    is_compensation: bool = False


@dataclass
class SalesRecord:
    """Запис історії продажів."""
    date: date
    product: str
    network: str
    sales_units: int
    sales_uah: float
    margin_pct: float


@dataclass
class ClientFinance:
    """Фінансові умови клієнта (мережі)."""
    network: str
    bonus_pct: float = 0.0
    return_plan_pct: float = 0.0
    return_fact_pct: float = 0.0
    compensation_pct: float = 0.0


@dataclass
class CostStandard:
    """Норматив витрат на продукт."""
    product: str
    chef_salary: float = 0.0
    variable_coeff: float = 0.155
    retail_price: float = 0.0
    cost_price: float = 0.0


@dataclass
class Product:
    """Товар з каталогу."""
    name: str
    group: str


@dataclass
class Settings:
    """Глобальні налаштування."""
    variable_cost_coeff: float = 0.155
    etalon_shift_days: int = 32


@dataclass
class EtalonMetrics:
    """Метрики еталонного періоду."""
    sales_units: int = 0
    sales_uah: float = 0.0
    margin_pct: float = 0.0
    bonus_pct: float = 0.0
    return_pct: float = 0.0
    revenue_net: float = 0.0
    price_per_unit: float = 0.0
    cost_price: float = 0.0
    seasonality_coeff: float = 1.0
    is_new_product: bool = False


@dataclass
class PromoMetrics:
    """Метрики акційного періоду."""
    sales_units: int = 0
    sales_uah: float = 0.0
    margin_pct: float = 0.0
    bonus_pct: float = 0.0
    return_pct: float = 0.0
    activation_cost: float = 0.0
    revenue_net: float = 0.0


@dataclass
class ExtraCosts:
    """Додаткові витрати на зростання."""
    delta_units: int = 0
    delta_uah: float = 0.0
    salary_cost: float = 0.0
    variable_cost: float = 0.0
    total: float = 0.0


@dataclass
class PLResult:
    """Результат розрахунку PL."""
    mode: str
    etalon_period: tuple[date, date]
    promo_period: tuple[date, date]
    etalon: EtalonMetrics
    promo: PromoMetrics
    extra_costs: ExtraCosts
    pl_uah: float = 0.0
    pl_pct: float = 0.0
    needs_manual_input: bool = False
    recommendations: list[str] = field(default_factory=list)
