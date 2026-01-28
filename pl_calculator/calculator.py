"""
Калькулятор PL (Profit/Loss) для акцій.
"""

from dataclasses import replace
from datetime import date, timedelta
from enum import Enum
from typing import Optional

from pl_calculator.models import (
    EtalonMetrics,
    PromoMetrics,
    ExtraCosts,
    PLResult,
)
from pl_calculator.data_manager import DataManager


class CalculationMode(Enum):
    """Режим розрахунку."""
    PLAN = "PLAN"
    FACT = "FACT"


class PLCalculator:
    """Калькулятор прибутковості акцій."""
    
    def __init__(self, data_manager: DataManager):
        self.dm = data_manager
    
    def calculate_etalon_period(
        self, 
        promo_start: date, 
        promo_end: date,
    ) -> tuple[date, date]:
        """Крок 1: Визначення еталонного періоду (32 дні назад)."""
        shift_days = self.dm.settings.etalon_shift_days
        promo_duration = (promo_end - promo_start).days
        
        etalon_end = promo_start - timedelta(days=shift_days)
        etalon_start = etalon_end - timedelta(days=promo_duration)
        
        return etalon_start, etalon_end
    
    def calculate_etalon_metrics(
        self,
        product: str,
        network: str,
        etalon_start: date,
        etalon_end: date,
    ) -> EtalonMetrics:
        """Крок 2: Базовий розрахунок еталонного періоду."""
        sales = self.dm.get_sales_history(product, etalon_start, etalon_end, network)
        finance = self.dm.get_client_finance(network)
        cost_std = self.dm.get_cost_standard(product)
        
        if not sales:
            return EtalonMetrics(is_new_product=True)
        
        total_units = sum(s.sales_units for s in sales)
        total_uah = sum(s.sales_uah for s in sales)
        avg_margin = sum(s.margin_pct for s in sales) / len(sales)
        
        # Чистий дохід = Продажі × (Маржа - Бонус - Повернення) / 100
        revenue_net = total_uah * (avg_margin - finance.bonus_pct - finance.return_plan_pct) / 100
        price_per_unit = total_uah / total_units if total_units > 0 else 0
        
        return EtalonMetrics(
            sales_units=total_units,
            sales_uah=total_uah,
            margin_pct=avg_margin,
            bonus_pct=finance.bonus_pct,
            return_pct=finance.return_plan_pct,
            revenue_net=round(revenue_net, 2),
            price_per_unit=round(price_per_unit, 2),
            cost_price=cost_std.cost_price or (price_per_unit * (1 - avg_margin / 100)),
            is_new_product=False,
        )
    
    def calculate_promo_metrics(
        self,
        mode: CalculationMode,
        product: str,
        network: str,
        discount_pct: float,
        activation_cost: float,
        etalon: EtalonMetrics,
        growth_coeff: float = 1.0,
        seasonality_coeff: float = 1.0,
        fact_sales_units: int = 0,
        fact_sales_uah: float = 0.0,
        fact_margin_pct: float = 0.0,
        discount_as_compensation: bool = False,
    ) -> PromoMetrics:
        """Крок 3: Розрахунок акційного періоду (План/Факт)."""
        finance = self.dm.get_client_finance(network)
        
        if mode == CalculationMode.FACT:
            promo_units = fact_sales_units
            promo_uah = fact_sales_uah
            margin_pct = fact_margin_pct
            return_pct = finance.return_fact_pct
            
            # Якщо знижка компенсацією — віднімаємо від маржі
            if discount_as_compensation:
                margin_pct -= discount_pct
        else:
            # PLAN режим
            etalon_price = etalon.price_per_unit
            promo_units = int(etalon.sales_units * growth_coeff * seasonality_coeff)
            promo_price = etalon_price * (1 - discount_pct / 100)
            promo_uah = promo_units * promo_price
            return_pct = finance.return_plan_pct
            
            # Маржа акційна = (ціна акційна - собівартість) / ціна акційна
            if promo_price > 0 and etalon.cost_price > 0:
                margin_pct = ((promo_price - etalon.cost_price) / promo_price) * 100
            else:
                margin_pct = etalon.margin_pct
        
        # Чистий дохід акції
        revenue_net = promo_uah * (margin_pct - finance.bonus_pct - return_pct) / 100 - activation_cost
        
        return PromoMetrics(
            sales_units=promo_units,
            sales_uah=round(promo_uah, 2),
            margin_pct=round(margin_pct, 2),
            bonus_pct=finance.bonus_pct,
            return_pct=return_pct,
            activation_cost=activation_cost,
            revenue_net=round(revenue_net, 2),
        )
    
    def calculate_extra_costs(
        self,
        product: str,
        etalon: EtalonMetrics,
        promo: PromoMetrics,
    ) -> ExtraCosts:
        """Крок 4: Додаткові витрати на зростання."""
        cost_std = self.dm.get_cost_standard(product)
        
        delta_units = promo.sales_units - etalon.sales_units
        delta_uah = promo.sales_uah - etalon.sales_uah
        
        # Витрати = (Δшт × ЗП_кондитера) + (Δгрн × коеф_змінних)
        salary_cost = delta_units * cost_std.chef_salary
        variable_cost = delta_uah * cost_std.variable_coeff
        
        return ExtraCosts(
            delta_units=delta_units,
            delta_uah=round(delta_uah, 2),
            salary_cost=round(salary_cost, 2),
            variable_cost=round(variable_cost, 2),
            total=round(salary_cost + variable_cost, 2),
        )
    
    def calculate_pl(
        self,
        etalon: EtalonMetrics,
        promo: PromoMetrics,
        extra_costs: ExtraCosts,
    ) -> tuple[float, float]:
        """Крок 5: Фінальний PL."""
        # PL = (Дохід_акції - Витрати_на_ріст) - Дохід_еталону
        pl_uah = (promo.revenue_net - extra_costs.total) - etalon.revenue_net
        pl_pct = (pl_uah / promo.sales_uah * 100) if promo.sales_uah > 0 else 0
        
        return round(pl_uah, 2), round(pl_pct, 2)
    
    def generate_recommendations(
        self,
        product: str,
        promo_start: date,
        pl_uah: float,
        pl_pct: float,
        promo: PromoMetrics,
        network: str,
    ) -> list[str]:
        """Генерація AI-рекомендацій."""
        recommendations = []
        
        # Перевірка частоти акцій
        freq_ok, freq_msg = self.dm.check_promo_frequency(product, promo_start)
        if not freq_ok:
            recommendations.append(f"⚠️ Увага: {freq_msg}")
        
        # Аналіз PL
        if pl_pct < 0:
            recommendations.append(f"❌ PL негативний ({pl_pct:.1f}%). Рекомендується переглянути умови.")
            alt_discount = max(0, promo.margin_pct * 0.3)
            recommendations.append(f"💡 Альтернативна пропозиція: Знижка {alt_discount:.1f}%")
        elif pl_pct < 5:
            recommendations.append(f"⚡ PL низький ({pl_pct:.1f}%). Акція на межі рентабельності.")
        else:
            recommendations.append(f"✅ PL позитивний ({pl_pct:.1f}%). Акція рентабельна.")
        
        # Перевірка повернення
        finance = self.dm.get_client_finance(network)
        if finance.return_fact_pct == 0:
            recommendations.append("⚠️ Перевірте коректність даних повернення (факт = 0%)")
        
        return recommendations
    
    def calculate_full(
        self,
        mode: CalculationMode,
        network: str,
        product: str,
        promo_start: date,
        promo_end: date,
        discount_pct: float,
        activation_cost: float = 0.0,
        growth_coeff: float = 1.5,
        seasonality_coeff: float = 1.0,
        fact_sales_units: int = 0,
        fact_sales_uah: float = 0.0,
        fact_margin_pct: float = 0.0,
        discount_as_compensation: bool = False,
        manual_etalon: Optional[EtalonMetrics] = None,
    ) -> PLResult:
        """Повний розрахунок PL."""
        etalon_start, etalon_end = self.calculate_etalon_period(promo_start, promo_end)
        
        # Еталонні метрики
        if manual_etalon:
            etalon = replace(manual_etalon, is_new_product=True)
        else:
            etalon = self.calculate_etalon_metrics(product, network, etalon_start, etalon_end)
            etalon = replace(etalon, seasonality_coeff=seasonality_coeff)
        
        # Якщо новинка без даних — повернути потребу в ручному введенні
        if etalon.is_new_product and manual_etalon is None:
            return PLResult(
                mode=mode.value,
                etalon_period=(etalon_start, etalon_end),
                promo_period=(promo_start, promo_end),
                etalon=etalon,
                promo=PromoMetrics(),
                extra_costs=ExtraCosts(),
                needs_manual_input=True,
            )
        
        # Розрахунок акції
        promo = self.calculate_promo_metrics(
            mode, product, network, discount_pct, activation_cost,
            etalon, growth_coeff, seasonality_coeff,
            fact_sales_units, fact_sales_uah, fact_margin_pct,
            discount_as_compensation,
        )
        
        # Додаткові витрати
        extra_costs = self.calculate_extra_costs(product, etalon, promo)
        
        # PL
        pl_uah, pl_pct = self.calculate_pl(etalon, promo, extra_costs)
        
        # Рекомендації
        recommendations = self.generate_recommendations(
            product, promo_start, pl_uah, pl_pct, promo, network
        )
        
        return PLResult(
            mode=mode.value,
            etalon_period=(etalon_start, etalon_end),
            promo_period=(promo_start, promo_end),
            etalon=etalon,
            promo=promo,
            extra_costs=extra_costs,
            pl_uah=pl_uah,
            pl_pct=pl_pct,
            needs_manual_input=False,
            recommendations=recommendations,
        )
