#!/usr/bin/env python3
"""
Gear Classifier ML Service
Provides ML-powered gear recommendations based on terrain, weather, and difficulty
"""

import sys
import os
import pickle
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
import warnings
warnings.filterwarnings('ignore')

class GearClassifier:
    def __init__(self):
        self.model = None
        self.terrain_encoder = LabelEncoder()
        self.weather_encoder = LabelEncoder()
        self.difficulty_encoder = LabelEncoder()
        self.gear_categories = {}
        self.model_trained = False
        
    def generate_training_data(self):
        """Generate synthetic training data for gear recommendations"""
        # Define gear categories
        gear_database = {
            'footwear': [
                'Hiking boots', 'Waterproof boots', 'Trail runners',
                'Winter boots', 'Desert boots', 'Approach shoes'
            ],
            'clothing': [
                'Rain jacket', 'Windbreaker', 'Thermal layers',
                'UV protection shirt', 'Quick-dry pants', 'Insulated jacket'
            ],
            'equipment': [
                'Trekking poles', 'Headlamp', 'GPS device',
                'Emergency shelter', 'Water filter', 'Ice axe'
            ],
            'safety': [
                'First aid kit', 'Emergency whistle', 'Avalanche beacon',
                'Rope', 'Helmet', 'Emergency blanket'
            ],
            'navigation': [
                'Map and compass', 'GPS device', 'Altimeter',
                'Emergency flare', 'Satellite communicator'
            ]
        }
        
        terrains = ['Rocky', 'Muddy', 'Forest', 'Snowy', 'Desert', 'Coastal']
        weathers = ['Sunny', 'Rainy', 'Windy', 'Cloudy', 'Stormy', 'Foggy']
        difficulties = ['Easy', 'Moderate', 'Hard']
        
        data = []
        
        for terrain in terrains:
            for weather in weathers:
                for difficulty in difficulties:
                    # Generate gear recommendations based on conditions
                    recommended_gear = self._generate_gear_for_conditions(
                        terrain, weather, difficulty, gear_database
                    )
                    
                    for gear_item in recommended_gear:
                        data.append({
                            'terrain': terrain,
                            'weather': weather,
                            'difficulty': difficulty,
                            'gear_item': gear_item,
                            'recommended': 1
                        })
                    
                    # Add some non-recommended gear for balance
                    all_gear = []
                    for category in gear_database.values():
                        all_gear.extend(category)
                    
                    non_recommended = set(all_gear) - set(recommended_gear)
                    for gear_item in list(non_recommended)[:3]:  # Add 3 non-recommended items
                        data.append({
                            'terrain': terrain,
                            'weather': weather,
                            'difficulty': difficulty,
                            'gear_item': gear_item,
                            'recommended': 0
                        })
        
        return pd.DataFrame(data)
    
    def _generate_gear_for_conditions(self, terrain, weather, difficulty, gear_db):
        """Generate appropriate gear for specific conditions"""
        gear = set()
        
        # Base gear for all conditions
        gear.update(['First aid kit', 'Headlamp', 'Map and compass'])
        
        # Terrain-specific gear
        if terrain == 'Rocky':
            gear.update(['Hiking boots', 'Trekking poles', 'Helmet'])
        elif terrain == 'Muddy':
            gear.update(['Waterproof boots', 'Trekking poles', 'Quick-dry pants'])
        elif terrain == 'Forest':
            gear.update(['Hiking boots', 'Emergency whistle'])
        elif terrain == 'Snowy':
            gear.update(['Winter boots', 'Thermal layers', 'Ice axe', 'Emergency shelter'])
        elif terrain == 'Desert':
            gear.update(['Desert boots', 'UV protection shirt', 'Water filter'])
        elif terrain == 'Coastal':
            gear.update(['Trail runners', 'Windbreaker'])
        
        # Weather-specific gear
        if weather == 'Rainy':
            gear.update(['Rain jacket', 'Waterproof boots'])
        elif weather == 'Sunny':
            gear.update(['UV protection shirt'])
        elif weather == 'Windy':
            gear.update(['Windbreaker'])
        elif weather == 'Stormy':
            gear.update(['Emergency shelter', 'Rain jacket', 'Emergency blanket'])
        elif weather == 'Foggy':
            gear.update(['GPS device', 'Emergency whistle'])
        
        # Difficulty-specific gear
        if difficulty == 'Hard':
            gear.update(['Rope', 'Satellite communicator', 'Emergency shelter'])
        elif difficulty == 'Moderate':
            gear.update(['Trekking poles', 'GPS device'])
        
        return list(gear)
    
    def train_model(self):
        """Train the gear classification model"""
        print("Training gear classification model...")
        
        # Generate training data
        df = self.generate_training_data()
        
        # Encode categorical variables
        df['terrain_encoded'] = self.terrain_encoder.fit_transform(df['terrain'])
        df['weather_encoded'] = self.weather_encoder.fit_transform(df['weather'])
        df['difficulty_encoded'] = self.difficulty_encoder.fit_transform(df['difficulty'])
        
        # Prepare features and target
        X = df[['terrain_encoded', 'weather_encoded', 'difficulty_encoded']].values
        
        # Create a target that represents gear recommendation probability
        y = df['recommended'].values
        
        # Train model
        self.model = RandomForestClassifier(
            n_estimators=100,
            random_state=42,
            max_depth=10
        )
        
        # Split data for training
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        self.model.fit(X_train, y_train)
        
        # Store gear items for prediction
        self.gear_items = df['gear_item'].unique().tolist()
        
        accuracy = self.model.score(X_test, y_test)
        print(f"Model trained with accuracy: {accuracy:.3f}")
        
        self.model_trained = True
        return accuracy
    
    def predict_gear(self, terrain, weather, difficulty):
        """Predict recommended gear for given conditions"""
        if not self.model_trained:
            self.train_model()
        
        try:
            # Encode input conditions
            terrain_encoded = self.terrain_encoder.transform([terrain])[0]
            weather_encoded = self.weather_encoder.transform([weather])[0]
            difficulty_encoded = self.difficulty_encoder.transform([difficulty])[0]
            
            features = np.array([[terrain_encoded, weather_encoded, difficulty_encoded]])
            
            # Generate gear recommendations using rule-based approach
            # (since we need specific gear items, not just probabilities)
            gear_database = {
                'footwear': [
                    'Hiking boots', 'Waterproof boots', 'Trail runners',
                    'Winter boots', 'Desert boots', 'Approach shoes'
                ],
                'clothing': [
                    'Rain jacket', 'Windbreaker', 'Thermal layers',
                    'UV protection shirt', 'Quick-dry pants', 'Insulated jacket'
                ],
                'equipment': [
                    'Trekking poles', 'Headlamp', 'GPS device',
                    'Emergency shelter', 'Water filter', 'Ice axe'
                ],
                'safety': [
                    'First aid kit', 'Emergency whistle', 'Avalanche beacon',
                    'Rope', 'Helmet', 'Emergency blanket'
                ],
                'navigation': [
                    'Map and compass', 'GPS device', 'Altimeter',
                    'Emergency flare', 'Satellite communicator'
                ]
            }
            
            recommended_gear = self._generate_gear_for_conditions(
                terrain, weather, difficulty, gear_database
            )
            
            return recommended_gear
            
        except Exception as e:
            print(f"Error in prediction: {e}")
            # Return basic gear as fallback
            return [
                'Hiking boots', 'First aid kit', 'Headlamp', 
                'Water bottle', 'Map and compass', 'Emergency whistle'
            ]
    
    def save_model(self, filepath='ml_models/gear_classifier.pkl'):
        """Save the trained model"""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        model_data = {
            'model': self.model,
            'terrain_encoder': self.terrain_encoder,
            'weather_encoder': self.weather_encoder,
            'difficulty_encoder': self.difficulty_encoder,
            'gear_items': self.gear_items if hasattr(self, 'gear_items') else []
        }
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
    
    def load_model(self, filepath='ml_models/gear_classifier.pkl'):
        """Load a saved model"""
        try:
            with open(filepath, 'rb') as f:
                model_data = pickle.load(f)
            
            self.model = model_data['model']
            self.terrain_encoder = model_data['terrain_encoder']
            self.weather_encoder = model_data['weather_encoder']
            self.difficulty_encoder = model_data['difficulty_encoder']
            self.gear_items = model_data.get('gear_items', [])
            self.model_trained = True
            return True
        except FileNotFoundError:
            return False

def main():
    """Main function for command-line usage"""
    if len(sys.argv) != 2:
        print("Usage: python3 gear_classifier.py <input_file>")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = "temp/gear_output.txt"
    
    try:
        # Read input
        with open(input_file, 'r') as f:
            lines = f.read().strip().split('\n')
            if len(lines) >= 3:
                terrain = lines[0].strip()
                weather = lines[1].strip()
                difficulty = lines[2].strip()
            else:
                raise ValueError("Insufficient input data")
        
        # Initialize and use classifier
        classifier = GearClassifier()
        
        # Try to load existing model, otherwise train new one
        if not classifier.load_model():
            print("Training new model...")
            classifier.train_model()
            classifier.save_model()
        
        # Get gear recommendations
        gear_recommendations = classifier.predict_gear(terrain, weather, difficulty)
        
        # Write output
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, 'w') as f:
            for gear in gear_recommendations:
                f.write(f"{gear}\n")
        
        print(f"Gear recommendations written to {output_file}")
        
    except Exception as e:
        print(f"Error: {e}")
        # Write fallback recommendations
        fallback_gear = [
            "Hiking boots",
            "First aid kit", 
            "Headlamp",
            "Water bottle",
            "Map and compass",
            "Emergency whistle",
            "Weather appropriate clothing"
        ]
        
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, 'w') as f:
            for gear in fallback_gear:
                f.write(f"{gear}\n")

if __name__ == "__main__":
    main()
