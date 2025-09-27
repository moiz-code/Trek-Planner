#!/usr/bin/env python3
"""
Weather Prediction ML Service
Predicts rainfall probability based on temperature, humidity, and wind speed
"""

import sys
import os
import pickle
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
import warnings
warnings.filterwarnings('ignore')

class WeatherPredictor:
    def __init__(self):
        self.model = None
        self.model_trained = False
        self.feature_names = ['temperature', 'humidity', 'wind_speed']
        
    def generate_training_data(self, n_samples=1000):
        """Generate synthetic weather training data"""
        np.random.seed(42)
        
        data = []
        
        for _ in range(n_samples):
            # Generate realistic weather parameters
            temperature = np.random.normal(15, 12)  # Mean 15°C, std 12°C
            humidity = np.random.uniform(20, 100)   # 20-100% humidity
            wind_speed = np.random.exponential(10)  # Exponential distribution for wind
            wind_speed = min(wind_speed, 60)        # Cap at 60 km/h
            
            # Calculate rain probability based on meteorological principles
            rain_prob = self._calculate_rain_probability(temperature, humidity, wind_speed)
            
            # Add some noise to make it more realistic
            rain_prob += np.random.normal(0, 0.05)
            rain_prob = max(0, min(1, rain_prob))  # Ensure bounds
            
            data.append({
                'temperature': temperature,
                'humidity': humidity,
                'wind_speed': wind_speed,
                'rain_probability': rain_prob
            })
        
        return pd.DataFrame(data)
    
    def _calculate_rain_probability(self, temp, humidity, wind_speed):
        """Calculate rain probability using meteorological rules"""
        prob = 0.0
        
        # Humidity is the strongest predictor
        if humidity > 85:
            prob += 0.6
        elif humidity > 70:
            prob += 0.4
        elif humidity > 50:
            prob += 0.2
        else:
            prob += 0.05
        
        # Temperature effects
        if temp > 25:  # Hot weather can cause thunderstorms
            prob += 0.2
        elif temp < 5:  # Cold weather, might be snow instead
            prob += 0.1
        elif 10 <= temp <= 20:  # Optimal rain temperature
            prob += 0.15
        
        # Wind speed effects
        if wind_speed > 30:  # High winds indicate storms
            prob += 0.25
        elif wind_speed > 15:
            prob += 0.1
        elif wind_speed < 5:  # Very calm might mean stable weather
            prob -= 0.05
        
        # Interaction effects
        if temp > 20 and humidity > 80:  # Hot and humid = thunderstorms
            prob += 0.15
        
        if temp < 10 and wind_speed > 20:  # Cold and windy = storm systems
            prob += 0.1
        
        return max(0, min(1, prob))
    
    def train_model(self):
        """Train the weather prediction model"""
        print("Training weather prediction model...")
        
        # Generate training data
        df = self.generate_training_data()
        
        # Prepare features and target
        X = df[['temperature', 'humidity', 'wind_speed']].values
        y = df['rain_probability'].values
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Train Random Forest model (better for non-linear relationships)
        self.model = RandomForestRegressor(
            n_estimators=100,
            random_state=42,
            max_depth=10,
            min_samples_split=5
        )
        
        self.model.fit(X_train, y_train)
        
        # Evaluate model
        y_pred = self.model.predict(X_test)
        mse = mean_squared_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        print(f"Model trained - MSE: {mse:.4f}, R²: {r2:.4f}")
        
        self.model_trained = True
        return mse, r2
    
    def predict_rain_probability(self, temperature, humidity, wind_speed):
        """Predict rain probability for given weather conditions"""
        if not self.model_trained:
            self.train_model()
        
        try:
            # Prepare input features
            features = np.array([[temperature, humidity, wind_speed]])
            
            # Make prediction
            probability = self.model.predict(features)[0]
            
            # Ensure probability is within bounds
            probability = max(0.0, min(1.0, probability))
            
            return probability
            
        except Exception as e:
            print(f"Error in prediction: {e}")
            # Use fallback calculation
            return self._calculate_rain_probability(temperature, humidity, wind_speed)
    
    def get_feature_importance(self):
        """Get feature importance from the trained model"""
        if not self.model_trained:
            return None
        
        importance = self.model.feature_importances_
        feature_importance = dict(zip(self.feature_names, importance))
        return feature_importance
    
    def save_model(self, filepath='ml_models/weather_predictor.pkl'):
        """Save the trained model"""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        model_data = {
            'model': self.model,
            'feature_names': self.feature_names
        }
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
    
    def load_model(self, filepath='ml_models/weather_predictor.pkl'):
        """Load a saved model"""
        try:
            with open(filepath, 'rb') as f:
                model_data = pickle.load(f)
            
            self.model = model_data['model']
            self.feature_names = model_data['feature_names']
            self.model_trained = True
            return True
        except FileNotFoundError:
            return False
    
    def generate_weather_forecast(self, base_temp, base_humidity, base_wind, days=5):
        """Generate multi-day weather forecast"""
        forecast = []
        
        for day in range(days):
            # Add daily variation
            temp_var = np.random.normal(0, 3)  # ±3°C variation
            humidity_var = np.random.normal(0, 10)  # ±10% variation
            wind_var = np.random.normal(0, 5)  # ±5 km/h variation
            
            daily_temp = base_temp + temp_var
            daily_humidity = max(0, min(100, base_humidity + humidity_var))
            daily_wind = max(0, base_wind + wind_var)
            
            rain_prob = self.predict_rain_probability(daily_temp, daily_humidity, daily_wind)
            
            forecast.append({
                'day': day + 1,
                'temperature': round(daily_temp, 1),
                'humidity': round(daily_humidity, 1),
                'wind_speed': round(daily_wind, 1),
                'rain_probability': round(rain_prob, 3)
            })
        
        return forecast

def main():
    """Main function for command-line usage"""
    if len(sys.argv) != 2:
        print("Usage: python3 weather_predictor.py <input_file>")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = "temp/weather_output.txt"
    
    try:
        # Read input
        with open(input_file, 'r') as f:
            lines = f.read().strip().split('\n')
            if len(lines) >= 3:
                temperature = float(lines[0].strip())
                humidity = float(lines[1].strip())
                wind_speed = float(lines[2].strip())
            else:
                raise ValueError("Insufficient input data")
        
        # Initialize and use predictor
        predictor = WeatherPredictor()
        
        # Try to load existing model, otherwise train new one
        if not predictor.load_model():
            print("Training new model...")
            predictor.train_model()
            predictor.save_model()
        
        # Get weather prediction
        rain_probability = predictor.predict_rain_probability(temperature, humidity, wind_speed)
        
        # Write output
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, 'w') as f:
            f.write(f"{rain_probability}\n")
        
        print(f"Weather prediction written to {output_file}")
        print(f"Rain probability: {rain_probability:.1%}")
        
    except Exception as e:
        print(f"Error: {e}")
        # Write fallback prediction
        fallback_prob = 0.3  # Default 30% chance
        
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, 'w') as f:
            f.write(f"{fallback_prob}\n")

if __name__ == "__main__":
    main()
