import json
import os
from typing import List
from .models import WeatherRecord

class Storage:
    def __init__(self, filename: str = "data/weather.json"):
        self.filename = filename
        self._ensure_directory()
    
    def _ensure_directory(self):
        directory = os.path.dirname(self.filename)
        if directory:
            os.makedirs(directory, exist_ok=True)
    
    def save_records(self, records: List[WeatherRecord]):
        with open(self.filename, 'w', encoding='utf-8') as f:
            json.dump([record.to_dict() for record in records], 
                     f, ensure_ascii=False, indent=2)
    
    def load_records(self) -> List[WeatherRecord]:
        if not os.path.exists(self.filename):
            return []
        
        try:
            with open(self.filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return [WeatherRecord.from_dict(record) for record in data]
        except (json.JSONDecodeError, KeyError, TypeError):
            return []