import re
from datetime import datetime

class WeatherValidator:
    
    @staticmethod
    def validate_date(date_str: str) -> tuple:
        if not date_str or date_str.strip() == "":
            return False, "Дата не может быть пустой"
        
        pattern = r'^\d{4}-\d{2}-\d{2}$'
        if not re.match(pattern, date_str):
            return False, "Неверный формат даты. Используйте ГГГГ-ММ-ДД (например, 2024-12-25)"
        
        try:
            datetime.strptime(date_str, '%Y-%m-%d')
            return True, ""
        except ValueError:
            return False, "Такой даты не существует"
    
    @staticmethod
    def validate_temperature(temp_str: str) -> tuple:
        if not temp_str or temp_str.strip() == "":
            return False, 0, "Температура не может быть пустой"
        
        try:
            temp = float(temp_str)
            if temp < -50 or temp > 60:
                return False, 0, "Температура должна быть в диапазоне от -50 до +60 градусов"
            return True, temp, ""
        except ValueError:
            return False, 0, "Температура должна быть числом"
    
    @staticmethod
    def validate_description(desc: str) -> tuple:
        if not desc or desc.strip() == "":
            return False, "Описание погоды не может быть пустым"
        if len(desc) > 200:
            return False, "Описание не должно превышать 200 символов"
        return True, ""
    
    @staticmethod
    def validate_precipitation(precip_str: str) -> tuple:
        if not precip_str or precip_str.strip() == "":
            return True, False, ""
        
        precip_lower = precip_str.strip().lower()
        if precip_lower in ('да', 'yes', 'true', '1', '+'):
            return True, True, ""
        elif precip_lower in ('нет', 'no', 'false', '0', '-'):
            return True, False, ""
        else:
            return False, False, "Введите 'да' или 'нет' для осадков"