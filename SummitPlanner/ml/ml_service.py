#!/usr/bin/env python3
"""
ML Service Coordinator
Manages all machine learning services for the Trek Planner application
"""

import sys
import os
import json
import pickle
import hashlib
from datetime import datetime, timedelta
from functools import lru_cache
import pandas as pd
import numpy as np
from concurrent.futures import ThreadPoolExecutor

# Import individual ML components
from gear_classifier import GearClassifier
from weather_predictor import WeatherPredictor
from nlp_parser import NLPParser

class MLServiceCoordinator:
    def __init__(self):
        self.gear_classifier = GearClassifier()
        self.weather_predictor = WeatherPredictor()
        self.nlp_parser = NLPParser()
        self.temp_dir = "temp/"
        self.data_dir = "ml/data/"
        self.models_dir = "ml_models/"
        self.cache_dir = "cache/"
        
        # Performance tracking
        self.prediction_cache = {}
        self.cache_hits = 0
        self.cache_misses = 0
        
        # Thread pool for concurrent operations
        self.executor = ThreadPoolExecutor(max_workers=3)
        
        # Ensure directories exist
        for directory in [self.temp_dir, self.models_dir, self.cache_dir]:
            os.makedirs(directory, exist_ok=True)
        
        # Load cache from disk if available
        self._load_prediction_cache()
    
    def initialize_services(self):
        """Initialize all ML services and train models if needed"""
        print("Initializing ML services...")
        
        # Initialize weather data if not exists
        self._ensure_weather_data()
        
        # Train models if needed
        if not self.gear_classifier.load_model():
            print("Training gear classification model...")
            self.gear_classifier.train_model()
            self.gear_classifier.save_model()
        
        if not self.weather_predictor.load_model():
            print("Training weather prediction model...")
            self.weather_predictor.train_model()
            self.weather_predictor.save_model()
        
        print("ML services initialized successfully!")
    
    def _ensure_weather_data(self):
        """Ensure weather data exists for training"""
        weather_file = os.path.join(self.data_dir, "mock_weather_data.csv")
        if not os.path.exists(weather_file):
            print("Weather data not found, creating mock dataset...")
            self._generate_weather_data(weather_file)
    
    def _generate_weather_data(self, filepath):
        """Generate mock weather data if CSV doesn't exist"""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        # Generate one year of weather data
        start_date = datetime(2023, 1, 1)
        data = []
        
        for i in range(365):
            current_date = start_date + timedelta(days=i)
            
            # Generate realistic weather patterns based on season
            month = current_date.month
            
            # Temperature patterns (seasonal)
            if month in [12, 1, 2]:  # Winter
                base_temp = np.random.normal(5, 8)
            elif month in [3, 4, 5]:  # Spring
                base_temp = np.random.normal(18, 10)
            elif month in [6, 7, 8]:  # Summer
                base_temp = np.random.normal(28, 8)
            else:  # Fall
                base_temp = np.random.normal(15, 10)
            
            # Humidity (higher in summer, lower in winter)
            if month in [6, 7, 8]:
                humidity = np.random.normal(75, 15)
            else:
                humidity = np.random.normal(65, 20)
            humidity = max(20, min(100, humidity))
            
            # Wind speed (random with occasional high winds)
            wind_speed = np.random.exponential(15)
            wind_speed = min(wind_speed, 70)
            
            # Pressure (realistic atmospheric pressure)
            pressure = np.random.normal(1013, 8)
            
            # Visibility (affected by weather conditions)
            visibility = np.random.normal(9, 2)
            visibility = max(1, min(10, visibility))
            
            # Rainfall (based on humidity and temperature)
            rain_prob = (humidity / 100) * 0.7 + np.random.random() * 0.3
            if rain_prob > 0.6:
                rainfall = np.random.exponential(8)
            else:
                rainfall = 0.0
            
            data.append({
                'date': current_date.strftime('%Y-%m-%d'),
                'temperature': round(base_temp, 1),
                'humidity': round(humidity, 0),
                'wind_speed': round(wind_speed, 1),
                'pressure': round(pressure, 1),
                'visibility': round(visibility, 1),
                'rainfall': round(rainfall, 1)
            })
        
        # Save to CSV
        df = pd.DataFrame(data)
        df.to_csv(filepath, index=False)
        print(f"Generated weather data saved to {filepath}")
    
    @lru_cache(maxsize=128)
    def process_gear_request(self, terrain, weather, difficulty):
        """Process gear recommendation request with caching"""
        cache_key = f"gear_{terrain}_{weather}_{difficulty}"
        
        # Check cache first
        cached_result = self._get_from_cache(cache_key)
        if cached_result:
            self.cache_hits += 1
            return cached_result
        
        self.cache_misses += 1
        
        try:
            gear_list = self.gear_classifier.predict_gear(terrain, weather, difficulty)
            
            # Enhanced gear recommendations with categories
            categorized_gear = self._categorize_gear(gear_list, terrain, weather, difficulty)
            
            result = {
                'status': 'success',
                'gear': gear_list,
                'categorized_gear': categorized_gear,
                'terrain': terrain,
                'weather': weather,
                'difficulty': difficulty,
                'confidence': self._calculate_gear_confidence(terrain, weather, difficulty),
                'alternatives': self._get_gear_alternatives(terrain, weather, difficulty)
            }
            
            # Cache the result
            self._save_to_cache(cache_key, result)
            return result
            
        except Exception as e:
            fallback_result = {
                'status': 'error',
                'message': str(e),
                'gear': [
                    'Hiking boots', 'First aid kit', 'Headlamp',
                    'Water bottle', 'Map and compass', 'Emergency whistle'
                ],
                'confidence': 0.5
            }
            return fallback_result
    
    def process_weather_request(self, temperature, humidity, wind_speed):
        """Process weather prediction request with enhanced analysis"""
        cache_key = f"weather_{temperature}_{humidity}_{wind_speed}"
        
        # Check cache first
        cached_result = self._get_from_cache(cache_key)
        if cached_result:
            self.cache_hits += 1
            return cached_result
        
        self.cache_misses += 1
        
        try:
            rain_prob = self.weather_predictor.predict_rain_probability(
                temperature, humidity, wind_speed
            )
            
            # Enhanced weather analysis
            weather_analysis = self._analyze_weather_conditions(
                temperature, humidity, wind_speed, rain_prob
            )
            
            # Weather comfort index
            comfort_index = self._calculate_comfort_index(temperature, humidity, wind_speed)
            
            # UV index estimation
            uv_index = self._estimate_uv_index(temperature, humidity)
            
            # Visibility estimation
            visibility = self._estimate_visibility(humidity, wind_speed, rain_prob)
            
            result = {
                'status': 'success',
                'rain_probability': rain_prob,
                'analysis': weather_analysis,
                'comfort_index': comfort_index,
                'uv_index': uv_index,
                'visibility': visibility,
                'conditions': {
                    'temperature': temperature,
                    'humidity': humidity,
                    'wind_speed': wind_speed
                },
                'confidence': self._calculate_weather_confidence(temperature, humidity, wind_speed)
            }
            
            # Cache the result
            self._save_to_cache(cache_key, result)
            return result
            
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e),
                'rain_probability': 0.3,
                'confidence': 0.3
            }
    
    def process_nlp_request(self, query):
        """Process natural language query"""
        try:
            result = self.nlp_parser.parse_query(query)
            return {
                'status': 'success',
                'parsed_data': result,
                'query': query
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e),
                'response': ['Unable to process query. Please try again.']
            }
    
    def _analyze_weather_conditions(self, temp, humidity, wind_speed, rain_prob):
        """Provide detailed weather analysis"""
        analysis = []
        
        # Temperature analysis
        if temp < 0:
            analysis.append("⚠️ Freezing conditions - risk of ice formation")
        elif temp < 10:
            analysis.append("🥶 Cold conditions - dress warmly")
        elif temp > 30:
            analysis.append("🌡️ Hot conditions - stay hydrated")
        elif temp > 35:
            analysis.append("⚠️ Very hot - heat exhaustion risk")
        
        # Humidity analysis
        if humidity > 90:
            analysis.append("💧 Very high humidity - reduced evaporation")
        elif humidity > 70:
            analysis.append("🌫️ High humidity - muggy conditions")
        elif humidity < 30:
            analysis.append("🏜️ Low humidity - dry conditions")
        
        # Wind analysis
        if wind_speed > 40:
            analysis.append("💨 Strong winds - dangerous conditions")
        elif wind_speed > 25:
            analysis.append("🌬️ High winds - exercise caution")
        elif wind_speed > 15:
            analysis.append("🍃 Moderate winds - noticeable breeze")
        
        # Rain probability analysis
        if rain_prob > 0.8:
            analysis.append("☔ Very high chance of rain - postpone if possible")
        elif rain_prob > 0.6:
            analysis.append("🌧️ High chance of rain - carry full rain gear")
        elif rain_prob > 0.4:
            analysis.append("⛅ Moderate chance of rain - pack rain protection")
        elif rain_prob > 0.2:
            analysis.append("🌤️ Low chance of rain - good conditions")
        else:
            analysis.append("☀️ Very low chance of rain - excellent conditions")
        
        return analysis
    
    def generate_comprehensive_report(self, terrain, weather, difficulty, 
                                    temperature, humidity, wind_speed):
        """Generate a comprehensive trek planning report"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'conditions': {
                'terrain': terrain,
                'weather': weather,
                'difficulty': difficulty,
                'temperature': temperature,
                'humidity': humidity,
                'wind_speed': wind_speed
            }
        }
        
        # Get gear recommendations
        gear_result = self.process_gear_request(terrain, weather, difficulty)
        report['gear_recommendations'] = gear_result
        
        # Get weather prediction
        weather_result = self.process_weather_request(temperature, humidity, wind_speed)
        report['weather_prediction'] = weather_result
        
        # Calculate composite safety score
        safety_score = self._calculate_safety_score(
            terrain, weather, difficulty, temperature, humidity, wind_speed
        )
        report['safety_assessment'] = safety_score
        
        return report
    
    def _calculate_safety_score(self, terrain, weather, difficulty, temp, humidity, wind):
        """Calculate overall safety score for the trek"""
        score = 5.0  # Base score out of 10
        
        # Terrain difficulty
        terrain_scores = {
            'forest': 1.5, 'coastal': 1.0, 'rocky': 0.5,
            'muddy': -0.5, 'desert': -0.5, 'snowy': -1.0
        }
        score += terrain_scores.get(terrain.lower(), 0)
        
        # Weather conditions
        weather_scores = {
            'sunny': 2.0, 'cloudy': 1.0, 'windy': -0.5,
            'foggy': -1.0, 'rainy': -1.5, 'stormy': -3.0
        }
        score += weather_scores.get(weather.lower(), 0)
        
        # Difficulty
        difficulty_scores = {'easy': 1.0, 'moderate': 0, 'hard': -1.5}
        score += difficulty_scores.get(difficulty.lower(), 0)
        
        # Temperature extremes
        if temp < 0 or temp > 35:
            score -= 1.0
        elif temp < 5 or temp > 30:
            score -= 0.5
        
        # High humidity
        if humidity > 90:
            score -= 0.5
        
        # High wind
        if wind > 30:
            score -= 1.0
        elif wind > 20:
            score -= 0.5
        
        return {
            'score': max(0, min(10, score)),
            'recommendation': self._get_safety_recommendation(score),
            'factors': {
                'terrain_impact': terrain_scores.get(terrain.lower(), 0),
                'weather_impact': weather_scores.get(weather.lower(), 0),
                'difficulty_impact': difficulty_scores.get(difficulty.lower(), 0)
            }
        }
    
    def _get_safety_recommendation(self, score):
        """Get safety recommendation based on score"""
        if score >= 8:
            return "Excellent conditions - go ahead with confidence!"
        elif score >= 6:
            return "Good conditions - some precautions recommended"
        elif score >= 4:
            return "Moderate conditions - extra preparation needed"
        elif score >= 2:
            return "Poor conditions - consider postponing"
        else:
            return "Dangerous conditions - do not proceed"
    
    def _load_prediction_cache(self):
        """Load prediction cache from disk"""
        cache_file = os.path.join(self.cache_dir, "prediction_cache.pkl")
        try:
            if os.path.exists(cache_file):
                with open(cache_file, 'rb') as f:
                    self.prediction_cache = pickle.load(f)
        except Exception as e:
            print(f"Warning: Could not load cache: {e}")
            self.prediction_cache = {}
    
    def _save_prediction_cache(self):
        """Save prediction cache to disk"""
        cache_file = os.path.join(self.cache_dir, "prediction_cache.pkl")
        try:
            with open(cache_file, 'wb') as f:
                pickle.dump(self.prediction_cache, f)
        except Exception as e:
            print(f"Warning: Could not save cache: {e}")
    
    def _get_from_cache(self, cache_key):
        """Get result from cache with expiration"""
        if cache_key in self.prediction_cache:
            cached_data, timestamp = self.prediction_cache[cache_key]
            # Cache expires after 1 hour
            if (datetime.now() - timestamp).seconds < 3600:
                return cached_data
            else:
                del self.prediction_cache[cache_key]
        return None
    
    def _save_to_cache(self, cache_key, result):
        """Save result to cache with timestamp"""
        self.prediction_cache[cache_key] = (result, datetime.now())
        # Periodically save cache to disk
        if len(self.prediction_cache) % 10 == 0:
            self._save_prediction_cache()
    
    def _categorize_gear(self, gear_list, terrain, weather, difficulty):
        """Categorize gear into different types"""
        categories = {
            'navigation': [],
            'protection': [],
            'clothing': [],
            'safety': [],
            'tools': [],
            'hydration': [],
            'nutrition': []
        }
        
        for item in gear_list:
            item_lower = item.lower()
            if any(word in item_lower for word in ['map', 'compass', 'gps']):
                categories['navigation'].append(item)
            elif any(word in item_lower for word in ['jacket', 'pants', 'layer', 'clothing', 'boots']):
                categories['clothing'].append(item)
            elif any(word in item_lower for word in ['first aid', 'emergency', 'whistle', 'shelter']):
                categories['safety'].append(item)
            elif any(word in item_lower for word in ['water', 'bottle', 'hydration']):
                categories['hydration'].append(item)
            elif any(word in item_lower for word in ['pole', 'headlamp', 'rope', 'knife']):
                categories['tools'].append(item)
            elif any(word in item_lower for word in ['tent', 'tarp', 'sleeping']):
                categories['protection'].append(item)
            else:
                categories['tools'].append(item)
        
        return categories
    
    def _calculate_gear_confidence(self, terrain, weather, difficulty):
        """Calculate confidence in gear recommendations"""
        base_confidence = 0.7
        
        # Standard conditions get higher confidence
        if terrain.lower() in ['forest', 'rocky'] and weather.lower() in ['sunny', 'cloudy']:
            base_confidence += 0.2
        
        # Extreme conditions reduce confidence
        if weather.lower() in ['stormy'] or difficulty.lower() == 'hard':
            base_confidence -= 0.1
        
        return min(1.0, max(0.3, base_confidence))
    
    def _get_gear_alternatives(self, terrain, weather, difficulty):
        """Get alternative gear recommendations"""
        alternatives = {
            'budget': ['Basic hiking boots', 'Basic rain jacket', 'Standard backpack'],
            'premium': ['High-tech hiking boots', 'Gore-Tex jacket', 'Ultra-light gear'],
            'rental': ['Rental climbing gear', 'Rental winter equipment', 'Rental camping gear']
        }
        
        if difficulty.lower() == 'hard':
            return alternatives['premium']
        elif terrain.lower() in ['snowy', 'rocky']:
            return alternatives['rental']
        else:
            return alternatives['budget']
    
    def _calculate_comfort_index(self, temperature, humidity, wind_speed):
        """Calculate weather comfort index (0-100)"""
        # Base comfort from temperature (optimal 18-25°C)
        if 18 <= temperature <= 25:
            temp_comfort = 100
        elif 10 <= temperature < 18 or 25 < temperature <= 30:
            temp_comfort = 80
        elif 5 <= temperature < 10 or 30 < temperature <= 35:
            temp_comfort = 60
        else:
            temp_comfort = 30
        
        # Humidity comfort (optimal 40-60%)
        if 40 <= humidity <= 60:
            humidity_comfort = 100
        elif 30 <= humidity < 40 or 60 < humidity <= 70:
            humidity_comfort = 80
        elif humidity < 30 or humidity > 70:
            humidity_comfort = 50
        else:
            humidity_comfort = 30
        
        # Wind comfort (optimal < 15 km/h)
        if wind_speed < 15:
            wind_comfort = 100
        elif wind_speed < 25:
            wind_comfort = 80
        elif wind_speed < 35:
            wind_comfort = 60
        else:
            wind_comfort = 30
        
        # Weighted average
        comfort_index = (temp_comfort * 0.5 + humidity_comfort * 0.3 + wind_comfort * 0.2)
        return round(comfort_index)
    
    def _estimate_uv_index(self, temperature, humidity):
        """Estimate UV index based on temperature and humidity"""
        # Simple estimation - higher temp and lower humidity = higher UV
        base_uv = (temperature / 40) * 10  # 0-10 scale
        
        # Lower humidity often means clearer skies
        if humidity < 50:
            base_uv += 1
        elif humidity > 80:
            base_uv -= 1
        
        return max(0, min(11, round(base_uv, 1)))
    
    def _estimate_visibility(self, humidity, wind_speed, rain_prob):
        """Estimate visibility in kilometers"""
        base_visibility = 10.0  # km
        
        # High humidity reduces visibility
        if humidity > 90:
            base_visibility *= 0.5
        elif humidity > 80:
            base_visibility *= 0.7
        
        # Rain reduces visibility
        if rain_prob > 0.7:
            base_visibility *= 0.3
        elif rain_prob > 0.4:
            base_visibility *= 0.6
        
        # High wind can improve or worsen visibility
        if wind_speed > 30:
            base_visibility *= 0.8  # Dust/debris
        elif 15 < wind_speed <= 30:
            base_visibility *= 1.1  # Clears atmosphere
        
        return round(max(0.1, base_visibility), 1)
    
    def _calculate_weather_confidence(self, temperature, humidity, wind_speed):
        """Calculate confidence in weather predictions"""
        base_confidence = 0.85
        
        # Extreme values reduce confidence
        if temperature < -10 or temperature > 45:
            base_confidence -= 0.2
        if humidity > 95 or humidity < 10:
            base_confidence -= 0.1
        if wind_speed > 50:
            base_confidence -= 0.15
        
        return max(0.5, min(1.0, base_confidence))
    
    def get_performance_stats(self):
        """Get performance statistics"""
        total_requests = self.cache_hits + self.cache_misses
        hit_rate = self.cache_hits / total_requests if total_requests > 0 else 0
        
        return {
            'cache_hits': self.cache_hits,
            'cache_misses': self.cache_misses,
            'hit_rate': round(hit_rate * 100, 2),
            'cache_size': len(self.prediction_cache)
        }
    
    def clear_cache(self):
        """Clear prediction cache"""
        self.prediction_cache.clear()
        self.cache_hits = 0
        self.cache_misses = 0
        cache_file = os.path.join(self.cache_dir, "prediction_cache.pkl")
        if os.path.exists(cache_file):
            os.remove(cache_file)

def main():
    """Main function for service coordination"""
    coordinator = MLServiceCoordinator()
    
    if len(sys.argv) < 2:
        print("ML Service Coordinator")
        print("Usage:")
        print("  python3 ml_service.py init                    - Initialize all services")
        print("  python3 ml_service.py gear <terrain> <weather> <difficulty>")
        print("  python3 ml_service.py weather <temp> <humidity> <wind>")
        print("  python3 ml_service.py nlp '<query>'")
        print("  python3 ml_service.py report <terrain> <weather> <difficulty> <temp> <humidity> <wind>")
        return
    
    command = sys.argv[1].lower()
    
    try:
        if command == 'init':
            coordinator.initialize_services()
            print("All ML services initialized successfully!")
        
        elif command == 'gear':
            if len(sys.argv) != 5:
                print("Usage: python3 ml_service.py gear <terrain> <weather> <difficulty>")
                return
            
            terrain, weather, difficulty = sys.argv[2], sys.argv[3], sys.argv[4]
            result = coordinator.process_gear_request(terrain, weather, difficulty)
            print(json.dumps(result, indent=2))
        
        elif command == 'weather':
            if len(sys.argv) != 5:
                print("Usage: python3 ml_service.py weather <temp> <humidity> <wind>")
                return
            
            temp = float(sys.argv[2])
            humidity = float(sys.argv[3])
            wind = float(sys.argv[4])
            result = coordinator.process_weather_request(temp, humidity, wind)
            print(json.dumps(result, indent=2))
        
        elif command == 'nlp':
            if len(sys.argv) != 3:
                print("Usage: python3 ml_service.py nlp '<query>'")
                return
            
            query = sys.argv[2]
            result = coordinator.process_nlp_request(query)
            print(json.dumps(result, indent=2))
        
        elif command == 'report':
            if len(sys.argv) != 8:
                print("Usage: python3 ml_service.py report <terrain> <weather> <difficulty> <temp> <humidity> <wind>")
                return
            
            terrain, weather, difficulty = sys.argv[2], sys.argv[3], sys.argv[4]
            temp, humidity, wind = float(sys.argv[5]), float(sys.argv[6]), float(sys.argv[7])
            
            report = coordinator.generate_comprehensive_report(
                terrain, weather, difficulty, temp, humidity, wind
            )
            print(json.dumps(report, indent=2))
        
        else:
            print(f"Unknown command: {command}")
    
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
