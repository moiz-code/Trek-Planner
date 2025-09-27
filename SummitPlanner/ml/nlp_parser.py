#!/usr/bin/env python3
"""
NLP Parser Service
Parses natural language queries about trek planning and extracts structured information
"""

import sys
import os
import re
import json
from datetime import datetime

class NLPParser:
    def __init__(self):
        # Define keyword mappings
        self.terrain_keywords = {
            'rocky': ['rock', 'rocky', 'stone', 'boulder', 'cliff', 'mountain'],
            'muddy': ['mud', 'muddy', 'bog', 'marsh', 'swamp', 'wet'],
            'forest': ['forest', 'wood', 'tree', 'jungle', 'woodland'],
            'snowy': ['snow', 'snowy', 'winter', 'ice', 'frozen', 'cold'],
            'desert': ['desert', 'sand', 'dune', 'arid', 'hot', 'dry'],
            'coastal': ['coast', 'beach', 'shore', 'sea', 'ocean', 'coastal']
        }
        
        self.weather_keywords = {
            'sunny': ['sun', 'sunny', 'clear', 'bright', 'hot'],
            'rainy': ['rain', 'rainy', 'wet', 'storm', 'drizzle', 'shower'],
            'windy': ['wind', 'windy', 'breeze', 'gusty', 'blustery'],
            'cloudy': ['cloud', 'cloudy', 'overcast', 'gray', 'grey'],
            'stormy': ['storm', 'stormy', 'thunder', 'lightning', 'severe'],
            'foggy': ['fog', 'foggy', 'mist', 'misty', 'haze', 'hazy']
        }
        
        self.difficulty_keywords = {
            'easy': ['easy', 'simple', 'basic', 'beginner', 'gentle', 'light'],
            'moderate': ['moderate', 'medium', 'intermediate', 'normal'],
            'hard': ['hard', 'difficult', 'challenging', 'tough', 'extreme', 'advanced']
        }
        
        self.gear_keywords = [
            'gear', 'equipment', 'pack', 'carry', 'bring', 'need', 'require',
            'boots', 'jacket', 'backpack', 'water', 'food', 'tent', 'sleeping'
        ]
        
        self.safety_keywords = [
            'safe', 'safety', 'danger', 'dangerous', 'risk', 'risky',
            'precaution', 'warning', 'careful', 'hazard'
        ]
        
        self.months = {
            'january': 1, 'jan': 1, 'february': 2, 'feb': 2, 'march': 3, 'mar': 3,
            'april': 4, 'apr': 4, 'may': 5, 'june': 6, 'jun': 6,
            'july': 7, 'jul': 7, 'august': 8, 'aug': 8, 'september': 9, 'sep': 9,
            'october': 10, 'oct': 10, 'november': 11, 'nov': 11, 'december': 12, 'dec': 12
        }
    
    def parse_query(self, query):
        """Parse a natural language query and extract structured information"""
        query_lower = query.lower()
        
        # Extract different components
        terrain = self._extract_terrain(query_lower)
        weather = self._extract_weather(query_lower)
        difficulty = self._extract_difficulty(query_lower)
        month = self._extract_month(query_lower)
        query_type = self._determine_query_type(query_lower)
        
        # Generate response based on extracted information
        response = self._generate_response(
            query, terrain, weather, difficulty, month, query_type
        )
        
        return {
            'terrain': terrain,
            'weather': weather,
            'difficulty': difficulty,
            'month': month,
            'query_type': query_type,
            'response': response
        }
    
    def _extract_terrain(self, query):
        """Extract terrain type from query"""
        for terrain, keywords in self.terrain_keywords.items():
            for keyword in keywords:
                if keyword in query:
                    return terrain
        return None
    
    def _extract_weather(self, query):
        """Extract weather condition from query"""
        for weather, keywords in self.weather_keywords.items():
            for keyword in keywords:
                if keyword in query:
                    return weather
        return None
    
    def _extract_difficulty(self, query):
        """Extract difficulty level from query"""
        for difficulty, keywords in self.difficulty_keywords.items():
            for keyword in keywords:
                if keyword in query:
                    return difficulty
        return None
    
    def _extract_month(self, query):
        """Extract month from query"""
        for month_name, month_num in self.months.items():
            if month_name in query:
                return month_name
        return None
    
    def _determine_query_type(self, query):
        """Determine the type of query being asked"""
        if any(keyword in query for keyword in self.gear_keywords):
            return 'gear_recommendation'
        elif any(keyword in query for keyword in self.safety_keywords):
            return 'safety_inquiry'
        elif 'weather' in query or 'rain' in query or 'forecast' in query:
            return 'weather_inquiry'
        elif 'trail' in query or 'route' in query or 'path' in query:
            return 'trail_recommendation'
        else:
            return 'general_inquiry'
    
    def _generate_response(self, original_query, terrain, weather, difficulty, month, query_type):
        """Generate appropriate response based on extracted information"""
        response = []
        
        # Add analysis header
        response.append("🔍 Query Analysis:")
        response.append(f"Original Query: \"{original_query}\"")
        response.append("")
        
        # Add extracted information
        extracted_info = []
        if terrain:
            extracted_info.append(f"Terrain: {terrain.title()}")
        if weather:
            extracted_info.append(f"Weather: {weather.title()}")
        if difficulty:
            extracted_info.append(f"Difficulty: {difficulty.title()}")
        if month:
            extracted_info.append(f"Month: {month.title()}")
        
        if extracted_info:
            response.append("📋 Extracted Information:")
            response.extend(extracted_info)
            response.append("")
        
        # Generate specific recommendations based on query type
        if query_type == 'gear_recommendation':
            response.extend(self._generate_gear_response(terrain, weather, difficulty, month))
        elif query_type == 'safety_inquiry':
            response.extend(self._generate_safety_response(terrain, weather, difficulty))
        elif query_type == 'weather_inquiry':
            response.extend(self._generate_weather_response(terrain, weather, month))
        elif query_type == 'trail_recommendation':
            response.extend(self._generate_trail_response(terrain, weather, difficulty))
        else:
            response.extend(self._generate_general_response(terrain, weather, difficulty, month))
        
        return response
    
    def _generate_gear_response(self, terrain, weather, difficulty, month):
        """Generate gear-specific recommendations"""
        response = ["🎒 Gear Recommendations:"]
        
        # Basic gear
        basic_gear = [
            "Appropriate hiking footwear",
            "Weather-appropriate clothing layers",
            "First aid kit",
            "Water and hydration system",
            "Navigation tools (map, compass, GPS)",
            "Emergency whistle",
            "Headlamp with extra batteries"
        ]
        
        # Terrain-specific additions
        if terrain == 'rocky':
            basic_gear.extend([
                "Sturdy hiking boots with ankle support",
                "Trekking poles for stability",
                "Helmet for loose rock areas"
            ])
        elif terrain == 'muddy':
            basic_gear.extend([
                "Waterproof boots",
                "Gaiters to keep mud out",
                "Quick-dry clothing"
            ])
        elif terrain == 'snowy':
            basic_gear.extend([
                "Insulated winter boots",
                "Crampons or microspikes",
                "Warm layers and waterproof shell",
                "Emergency shelter"
            ])
        elif terrain == 'desert':
            basic_gear.extend([
                "Sun protection (hat, sunscreen, sunglasses)",
                "Extra water capacity",
                "Breathable, light-colored clothing"
            ])
        
        # Weather-specific additions
        if weather == 'rainy':
            basic_gear.extend([
                "Waterproof rain jacket and pants",
                "Waterproof pack cover",
                "Dry bags for electronics"
            ])
        elif weather == 'windy':
            basic_gear.extend([
                "Wind-resistant outer layer",
                "Secure hat or buff"
            ])
        elif weather == 'sunny':
            basic_gear.extend([
                "Sunscreen SPF 30+",
                "Sun hat with brim",
                "Sunglasses with UV protection"
            ])
        
        # Difficulty adjustments
        if difficulty == 'hard':
            basic_gear.extend([
                "Emergency shelter or bivvy",
                "Satellite communicator",
                "Extra food and water",
                "Advanced first aid supplies"
            ])
        
        for gear in basic_gear:
            response.append(f"• {gear}")
        
        return response
    
    def _generate_safety_response(self, terrain, weather, difficulty):
        """Generate safety-focused recommendations"""
        response = ["⚠️ Safety Recommendations:"]
        
        safety_tips = [
            "Inform someone of your planned route and return time",
            "Check weather conditions before departure",
            "Carry emergency communication device",
            "Know your limits and turn back if conditions worsen"
        ]
        
        # Terrain-specific safety
        if terrain == 'rocky':
            safety_tips.extend([
                "Watch for loose rocks and unstable surfaces",
                "Use three points of contact when scrambling",
                "Wear helmet in areas with rockfall risk"
            ])
        elif terrain == 'snowy':
            safety_tips.extend([
                "Be aware of avalanche conditions",
                "Carry emergency shelter for sudden weather changes",
                "Know signs of hypothermia and frostbite"
            ])
        elif terrain == 'muddy':
            safety_tips.extend([
                "Test footing carefully on slippery surfaces",
                "Avoid shortcuts through sensitive wetland areas",
                "Be prepared for slower progress"
            ])
        
        # Weather-specific safety
        if weather == 'stormy':
            safety_tips.extend([
                "Avoid exposed ridges during thunderstorms",
                "Seek shelter if lightning is present",
                "Consider postponing in severe weather"
            ])
        elif weather == 'foggy':
            safety_tips.extend([
                "Stay on marked trails in low visibility",
                "Use GPS and compass for navigation backup",
                "Make noise to alert others of your presence"
            ])
        
        for tip in safety_tips:
            response.append(f"• {tip}")
        
        return response
    
    def _generate_weather_response(self, terrain, weather, month):
        """Generate weather-related recommendations"""
        response = ["🌤️ Weather Considerations:"]
        
        if month:
            seasonal_info = self._get_seasonal_info(month)
            response.extend([f"• {info}" for info in seasonal_info])
        
        if weather:
            weather_advice = {
                'sunny': [
                    "Excellent conditions for trekking",
                    "Start early to avoid peak heat",
                    "Carry extra water and sun protection"
                ],
                'rainy': [
                    "Trails may be slippery and muddy",
                    "Consider waterproof gear essential",
                    "Check for flash flood warnings in canyons"
                ],
                'windy': [
                    "Be cautious on exposed ridges",
                    "Secure all loose gear",
                    "Wind chill can make it feel much colder"
                ],
                'stormy': [
                    "Consider postponing your trek",
                    "If caught in storm, seek immediate shelter",
                    "Avoid metal objects and high points"
                ]
            }
            
            if weather in weather_advice:
                response.extend([f"• {advice}" for advice in weather_advice[weather]])
        
        return response
    
    def _generate_trail_response(self, terrain, weather, difficulty):
        """Generate trail-specific recommendations"""
        response = ["🥾 Trail Recommendations:"]
        
        # General trail advice
        trail_tips = [
            "Choose trails appropriate for your experience level",
            "Research the trail beforehand and carry a map",
            "Leave no trace - pack out all trash"
        ]
        
        # Terrain-specific trail advice
        terrain_advice = {
            'rocky': [
                "Look for trails with good rock cairns or markers",
                "Consider routes with less exposure if weather is poor"
            ],
            'forest': [
                "Stick to marked trails to avoid getting lost",
                "Be aware of wildlife in the area"
            ],
            'desert': [
                "Choose shaded canyon routes during hot weather",
                "Plan for water sources along the route"
            ]
        }
        
        if terrain and terrain in terrain_advice:
            trail_tips.extend(terrain_advice[terrain])
        
        for tip in trail_tips:
            response.append(f"• {tip}")
        
        return response
    
    def _generate_general_response(self, terrain, weather, difficulty, month):
        """Generate general trek planning advice"""
        response = ["📝 General Trek Planning Advice:"]
        
        advice = [
            "Plan your route based on your experience and fitness level",
            "Check local conditions and regulations",
            "Prepare for changing weather conditions",
            "Carry the 10 essentials for outdoor safety"
        ]
        
        if terrain or weather or difficulty:
            advice.append("Use the standard planning interface for detailed recommendations")
            advice.append("based on your specific terrain, weather, and difficulty preferences")
        
        for item in advice:
            response.append(f"• {item}")
        
        return response
    
    def _get_seasonal_info(self, month):
        """Get seasonal information for a given month"""
        month_num = self.months.get(month, 0)
        
        if month_num in [12, 1, 2]:  # Winter
            return [
                "Winter conditions - prepare for cold and potential snow",
                "Daylight hours are shorter - start early",
                "Check for seasonal trail closures"
            ]
        elif month_num in [3, 4, 5]:  # Spring
            return [
                "Spring conditions - mud season may affect trails",
                "Weather can be unpredictable - layer clothing",
                "Great time for moderate elevation hikes"
            ]
        elif month_num in [6, 7, 8]:  # Summer
            return [
                "Summer conditions - hot weather and thunderstorms possible",
                "Start early to avoid afternoon heat",
                "Carry extra water for hydration"
            ]
        elif month_num in [9, 10, 11]:  # Fall
            return [
                "Fall conditions - beautiful weather but shorter days",
                "Watch for wet leaves making trails slippery",
                "Great time for hiking with cooler temperatures"
            ]
        else:
            return ["Check seasonal conditions for your area"]

def main():
    """Main function for command-line usage"""
    if len(sys.argv) != 2:
        print("Usage: python3 nlp_parser.py <input_file>")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = "temp/nlp_output.txt"
    
    try:
        # Read input query
        with open(input_file, 'r') as f:
            query = f.read().strip()
        
        if not query:
            raise ValueError("Empty query provided")
        
        # Initialize and use parser
        parser = NLPParser()
        result = parser.parse_query(query)
        
        # Write output
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, 'w') as f:
            for line in result['response']:
                f.write(f"{line}\n")
        
        print(f"NLP analysis written to {output_file}")
        print(f"Query type: {result['query_type']}")
        
    except Exception as e:
        print(f"Error: {e}")
        # Write error message
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, 'w') as f:
            f.write("Sorry, I couldn't understand your query.\n")
            f.write("Please try using more specific terms like:\n")
            f.write("• Terrain types: rocky, muddy, forest, snowy, desert, coastal\n")
            f.write("• Weather conditions: sunny, rainy, windy, cloudy, stormy, foggy\n")
            f.write("• Difficulty levels: easy, moderate, hard\n")

if __name__ == "__main__":
    main()
