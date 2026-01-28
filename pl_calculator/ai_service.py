"""
Сервіс ШІ для аналізу акцій через OpenAI API.
"""

import os
from typing import Optional
from dataclasses import dataclass

from pl_calculator.models import PLResult


@dataclass
class AIAnalysis:
    """Результат аналізу ШІ."""
    recommendation: str
    confidence: float
    suggested_discount: Optional[float] = None
    suggested_growth: Optional[float] = None
    risk_assessment: str = ""
    

class AIService:
    """Сервіс для роботи з OpenAI API."""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self._client = None
    
    @property
    def is_available(self) -> bool:
        """Перевірка доступності API."""
        return bool(self.api_key)
    
    def _get_client(self):
        """Ліниве створення клієнта OpenAI."""
        if self._client is None:
            try:
                from openai import OpenAI
                self._client = OpenAI(api_key=self.api_key)
            except ImportError:
                raise RuntimeError("Встановіть openai: pip install openai")
        return self._client
    
    def analyze_promo(
        self,
        result: PLResult,
        product: str,
        network: str,
        history_summary: str = "",
    ) -> AIAnalysis:
        """
        Аналіз акції через OpenAI.
        
        Args:
            result: Результат розрахунку PL
            product: Назва продукту
            network: Назва мережі
            history_summary: Підсумок історії продажів
            
        Returns:
            AIAnalysis з рекомендаціями
        """
        if not self.is_available:
            return AIAnalysis(
                recommendation="⚠️ API ключ не налаштовано. Встановіть OPENAI_API_KEY.",
                confidence=0.0,
                risk_assessment="Невідомо"
            )
        
        # Формуємо промпт
        prompt = self._build_prompt(result, product, network, history_summary)
        
        try:
            client = self._get_client()
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": """Ти — експерт з аналізу промо-акцій для кондитерської компанії.
Аналізуй КОНКРЕТНУ акцію на основі наданих даних. Відповідай українською.

ВАЖЛИВО:
- Давай рекомендації ТІЛЬКИ в межах цієї конкретної акції
- Посилайся на реальні цифри з розрахунку (приріст, маржа, PL)
- НЕ давай загальних порад типу "проводити моніторинг" чи "визначити цільову аудиторію"
- Фокусуйся на тому, ЩО МОЖНА ЗМІНИТИ в параметрах акції (знижка, обсяг, витрати)

Структура відповіді:
1. ОЦІНКА: [✅/⚠️/❌] + 1 речення з посиланням на ключову метрику (PL, приріст, маржа)
2. РИЗИКИ: конкретні ризики ЦІЄЇ акції на основі цифр (наприклад: "низька маржа 5% може не покрити непередбачених витрат")
3. РЕКОМЕНДАЦІЇ: що змінити в ЦЬОМУ розрахунку (наприклад: "зменшити знижку з 20% до 15%", "збільшити прогнозований обсяг")
4. АЛЬТЕРНАТИВА: запропонуй конкретну зміну параметрів з очікуваним ефектом"""
                    },
                    {
                        "role": "user", 
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=500,
            )
            
            recommendation = response.choices[0].message.content
            
            return AIAnalysis(
                recommendation=recommendation,
                confidence=0.85,
                risk_assessment="Проаналізовано ШІ"
            )
            
        except Exception as e:
            return AIAnalysis(
                recommendation=f"❌ Помилка API: {str(e)}",
                confidence=0.0,
                risk_assessment="Помилка"
            )
    
    def _build_prompt(
        self,
        result: PLResult,
        product: str,
        network: str,
        history_summary: str,
    ) -> str:
        """Формування промпту для аналізу."""
        etalon = result.etalon
        promo = result.promo
        extra = result.extra_costs
        
        # Розраховуємо ключові показники для аналізу
        units_growth = ((promo.sales_units / etalon.sales_units - 1) * 100) if etalon.sales_units > 0 else 0
        margin_change = promo.margin_pct - etalon.margin_pct
        
        prompt = f"""
АНАЛІЗ ПРОМО-АКЦІЇ

📦 ПРОДУКТ: {product}
🏪 МЕРЕЖА: {network}
📊 РЕЖИМ РОЗРАХУНКУ: {result.mode}

═══════════════════════════════════════
📈 ПОРІВНЯННЯ ПЕРІОДІВ
═══════════════════════════════════════

ЕТАЛОН (без акції):
• Продажі: {etalon.sales_units} шт = {etalon.sales_uah:.2f} грн
• Маржа: {etalon.margin_pct:.1f}%
• Чистий дохід: {etalon.revenue_net:.2f} грн

АКЦІЯ:
• Продажі: {promo.sales_units} шт = {promo.sales_uah:.2f} грн
• Маржа: {promo.margin_pct:.1f}%
• Чистий дохід: {promo.revenue_net:.2f} грн
• Витрати на активацію: {promo.activation_cost:.2f} грн

═══════════════════════════════════════
🔢 КЛЮЧОВІ МЕТРИКИ
═══════════════════════════════════════

• Приріст продажів: {extra.delta_units:+} шт ({units_growth:+.1f}%)
• Зміна маржі: {margin_change:+.1f}% (було {etalon.margin_pct:.1f}% → стало {promo.margin_pct:.1f}%)
• ЗП кондитера: {extra.salary_cost:.2f} грн
• Змінні витрати: {extra.variable_cost:.2f} грн

═══════════════════════════════════════
💰 ПІДСУМОК
═══════════════════════════════════════

PL АКЦІЇ: {result.pl_uah:+.2f} грн ({result.pl_pct:+.2f}%)
"""
        
        if history_summary:
            prompt += f"\n═══════════════════════════════════════\n📅 ІСТОРІЯ ПРОДАЖІВ\n═══════════════════════════════════════\n{history_summary}\n"
        
        prompt += """
═══════════════════════════════════════
❓ ПИТАННЯ ДЛЯ АНАЛІЗУ
═══════════════════════════════════════

1. Чи виправдовує приріст продажів втрату маржі?
2. Які параметри можна оптимізувати для кращого PL?
3. Чи є альтернативні параметри акції (знижка/обсяг)?"""
        
        return prompt


def get_history_summary(dm, product: str, network: str, months: int = 6) -> str:
    """
    Отримання підсумку історії продажів.
    
    Args:
        dm: DataManager
        product: Назва продукту
        network: Назва мережі
        months: Кількість місяців історії
        
    Returns:
        Текстовий підсумок
    """
    from datetime import date, timedelta
    
    end_date = date.today()
    start_date = end_date - timedelta(days=months * 30)
    
    sales = dm.get_sales_history(product, start_date, end_date, network)
    
    if not sales:
        return "Історія продажів відсутня."
    
    total_units = sum(s.sales_units for s in sales)
    total_uah = sum(s.sales_uah for s in sales)
    avg_margin = sum(s.margin_pct for s in sales) / len(sales)
    
    lines = [
        f"Період: {start_date} — {end_date}",
        f"Записів: {len(sales)}",
        f"Всього продано: {total_units} шт на {total_uah:.2f} грн",
        f"Середня маржа: {avg_margin:.1f}%",
    ]
    
    return "\n".join(lines)
