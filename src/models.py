from dataclasses import dataclass, asdict

@dataclass
class WeatherRecord:
    date: str
    temperature: float
    description: str
    precipitation: bool
    
    def __post_init__(self):
        if isinstance(self.temperature, str):
            self.temperature = float(self.temperature)
        if isinstance(self.precipitation, str):
            self.precipitation = self.precipitation.lower() in ('true', 'yes', 'да', '1')
    
    def to_dict(self):
        return {
            'date': self.date,
            'temperature': self.temperature,
            'description': self.description,
            'precipitation': self.precipitation
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            date=data['date'],
            temperature=data['temperature'],
            description=data['description'],
            precipitation=data['precipitation']
        )
    
    def matches_filter(self, filter_date: str = "", temp_threshold: float = None, 
                       temp_operator: str = ">") -> bool:
        if filter_date and self.date != filter_date:
            return False
        
        if temp_threshold is not None:
            if temp_operator == ">" and not (self.temperature > temp_threshold):
                return False
            elif temp_operator == ">=" and not (self.temperature >= temp_threshold):
                return False
            elif temp_operator == "<" and not (self.temperature < temp_threshold):
                return False
            elif temp_operator == "<=" and not (self.temperature <= temp_threshold):
                return False
            elif temp_operator == "==" and not (self.temperature == temp_threshold):
                return False
        
        return True