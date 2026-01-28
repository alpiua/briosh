"""
PL Calculator - Калькулятор прибутковості кондитерських акцій.
"""

from pl_calculator.models import (
    PromoSchedule,
    SalesRecord,
    ClientFinance,
    CostStandard,
    Product,
    EtalonMetrics,
    PromoMetrics,
    ExtraCosts,
    PLResult,
)
from pl_calculator.data_manager import DataManager
from pl_calculator.calculator import PLCalculator, CalculationMode

__version__ = "2.0.0"
__all__ = [
    "DataManager",
    "PLCalculator",
    "CalculationMode",
    "PromoSchedule",
    "SalesRecord",
    "ClientFinance",
    "CostStandard",
    "Product",
    "EtalonMetrics",
    "PromoMetrics",
    "ExtraCosts",
    "PLResult",
]
