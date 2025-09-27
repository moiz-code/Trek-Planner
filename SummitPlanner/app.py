#!/usr/bin/env python3
"""
Trek Planner 2025 - Web Application
Modern GUI interface for intelligent trek planning with ML integration
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_cors import CORS
import os
import sys
import json
import logging
from datetime import datetime
import traceback

# Add ML directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'ml'))

# Import ML services
try:
    from ml_service import MLServiceCoordinator
    from gear_classifier import GearClassifier
    from weather_predictor import WeatherPredictor
    from nlp_parser import NLPParser
    ML_AVAILABLE = True
except ImportError as e:
    print(f"Warning: ML services not available: {e}")
    ML_AVAILABLE = False

app = Flask(__name__)
CORS(app)
app.secret_key = 'trek_planner_2025_secret_key'

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize ML coordinator
ml_coordinator = None
if ML_AVAILABLE:
    try:
        ml_coordinator = MLServiceCoordinator()
        ml_coordinator.initialize_services()
        logger.info("ML services initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize ML services: {e}")
        ml_coordinator = None

# Application constants
TERRAIN_TYPES = ['Rocky', 'Muddy', 'Forest', 'Snowy', 'Desert', 'Coastal']
WEATHER_CONDITIONS = ['Sunny', 'Rainy', 'Windy', 'Cloudy', 'Stormy', 'Foggy']
DIFFICULTY_LEVELS = ['Easy', 'Moderate', 'Hard']
EXPERIENCE_LEVELS = ['Beginner', 'Intermediate', 'Expert']

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html', 
                         terrain_types=TERRAIN_TYPES,
                         weather_conditions=WEATHER_CONDITIONS,
                         difficulty_levels=DIFFICULTY_LEVELS,
                         experience_levels=EXPERIENCE_LEVELS)

@app.route('/plan')
def plan():
    """Trek planning interface"""
    return render_template('plan.html',
                         terrain_types=TERRAIN_TYPES,
                         weather_conditions=WEATHER_CONDITIONS,
                         difficulty_levels=DIFFICULTY_LEVELS,
                         experience_levels=EXPERIENCE_LEVELS)

@app.route('/weather')
def weather():
    """Weather prediction interface"""
    return render_template('weather.html')

@app.route('/gear')
def gear():
    """Gear recommendation interface"""
    return render_template('gear.html',
                         terrain_types=TERRAIN_TYPES,
                         weather_conditions=WEATHER_CONDITIONS,
                         difficulty_levels=DIFFICULTY_LEVELS)

@app.route('/nlp')
def nlp():
    """Natural language interface"""
    return render_template('nlp.html')

@app.route('/api/plan', methods=['POST'])
def api_plan_trek():
    """API endpoint for trek planning"""
    try:
        data = request.get_json()
        
        terrain = data.get('terrain', 'Forest')
        weather = data.get('weather', 'Sunny')
        difficulty = data.get('difficulty', 'Moderate')
        experience = data.get('experience', 'Intermediate')
        temperature = float(data.get('temperature', 20))
        humidity = float(data.get('humidity', 60))
        wind_speed = float(data.get('wind_speed', 10))
        
        result = {
            'success': True,
            'terrain': terrain,
            'weather': weather,
            'difficulty': difficulty,
            'experience': experience,
            'conditions': {
                'temperature': temperature,
                'humidity': humidity,
                'wind_speed': wind_speed
            }
        }
        
        # Get comprehensive recommendations
        if ml_coordinator:
            try:
                # Get ML-powered recommendations
                gear_result = ml_coordinator.process_gear_request(terrain, weather, difficulty)
                weather_result = ml_coordinator.process_weather_request(temperature, humidity, wind_speed)
                safety_assessment = ml_coordinator._calculate_safety_score(
                    terrain, weather, difficulty, temperature, humidity, wind_speed
                )
                
                result.update({
                    'gear_recommendations': gear_result.get('gear', []),
                    'weather_prediction': weather_result,
                    'safety_assessment': safety_assessment,
                    'ml_powered': True
                })
                
            except Exception as e:
                logger.error(f"ML service error: {e}")
                result['ml_powered'] = False
        else:
            result['ml_powered'] = False
        
        # Add fallback recommendations
        result['trail_recommendations'] = get_trail_recommendations(terrain, difficulty, weather)
        result['safety_tips'] = get_safety_tips(terrain, weather, difficulty)
        result['timing_recommendations'] = get_timing_recommendations(difficulty, weather)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error in trek planning: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/weather', methods=['POST'])
def api_weather_prediction():
    """API endpoint for weather prediction"""
    try:
        data = request.get_json()
        
        temperature = float(data.get('temperature', 20))
        humidity = float(data.get('humidity', 60))
        wind_speed = float(data.get('wind_speed', 10))
        
        result = {
            'success': True,
            'input': {
                'temperature': temperature,
                'humidity': humidity,
                'wind_speed': wind_speed
            }
        }
        
        if ml_coordinator:
            try:
                weather_result = ml_coordinator.process_weather_request(temperature, humidity, wind_speed)
                result.update(weather_result)
                result['ml_powered'] = True
            except Exception as e:
                logger.error(f"Weather prediction error: {e}")
                result['ml_powered'] = False
                result['rain_probability'] = 0.3
        else:
            result['ml_powered'] = False
            result['rain_probability'] = 0.3
        
        # Add weather analysis
        result['weather_analysis'] = analyze_weather_conditions(temperature, humidity, wind_speed)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error in weather prediction: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/gear', methods=['POST'])
def api_gear_recommendation():
    """API endpoint for gear recommendations"""
    try:
        data = request.get_json()
        
        terrain = data.get('terrain', 'Forest')
        weather = data.get('weather', 'Sunny')
        difficulty = data.get('difficulty', 'Moderate')
        
        result = {
            'success': True,
            'terrain': terrain,
            'weather': weather,
            'difficulty': difficulty
        }
        
        if ml_coordinator:
            try:
                gear_result = ml_coordinator.process_gear_request(terrain, weather, difficulty)
                result.update(gear_result)
                result['ml_powered'] = True
            except Exception as e:
                logger.error(f"Gear recommendation error: {e}")
                result['ml_powered'] = False
        else:
            result['ml_powered'] = False
        
        # Add fallback gear recommendations
        if not result.get('gear'):
            result['gear'] = get_fallback_gear(terrain, weather, difficulty)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error in gear recommendation: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/nlp', methods=['POST'])
def api_nlp_query():
    """API endpoint for natural language processing"""
    try:
        data = request.get_json()
        query = data.get('query', '').strip()
        
        if not query:
            return jsonify({'success': False, 'error': 'Query cannot be empty'}), 400
        
        result = {
            'success': True,
            'query': query
        }
        
        if ml_coordinator:
            try:
                nlp_result = ml_coordinator.process_nlp_request(query)
                result.update(nlp_result)
                result['ml_powered'] = True
            except Exception as e:
                logger.error(f"NLP processing error: {e}")
                result['ml_powered'] = False
        else:
            result['ml_powered'] = False
        
        # Add fallback response
        if not result.get('parsed_data'):
            result['response'] = process_fallback_query(query)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error in NLP processing: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/health')
def api_health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'ml_available': ML_AVAILABLE,
        'ml_coordinator_ready': ml_coordinator is not None,
        'timestamp': datetime.now().isoformat()
    })

def get_trail_recommendations(terrain, difficulty, weather):
    """Get trail recommendations based on conditions"""
    trails = {
        'rocky_easy': [
            "Boulder Garden Trail - Easy rock hopping with scenic views",
            "Stone Bridge Path - Well-marked rocky trail with moderate elevation"
        ],
        'rocky_moderate': [
            "Ridge Rock Trail - Moderate rock scrambling with panoramic views",
            "Cliff Face Route - Challenging rock navigation with safety cables"
        ],
        'rocky_hard': [
            "Peak Assault Route - Technical rock climbing and scrambling",
            "Alpine Rock Circuit - Multi-day rocky terrain with camping"
        ],
        'forest_easy': [
            "Woodland Nature Trail - Gentle forest walk with wildlife viewing",
            "Pine Grove Loop - Easy forest circuit with educational stations"
        ],
        'forest_moderate': [
            "Canopy Trail - Moderate forest hike with tree platforms",
            "River Forest Route - Forest trail following mountain streams"
        ],
        'forest_hard': [
            "Deep Forest Expedition - Multi-day backcountry forest trek",
            "Wilderness Traverse - Challenging off-trail forest navigation"
        ]
    }
    
    key = f"{terrain.lower()}_{difficulty.lower()}"
    trail_list = trails.get(key, ["No specific trails found for these conditions"])
    
    # Modify recommendations based on weather
    if weather.lower() in ['rainy', 'stormy'] and len(trail_list) > 0:
        trail_list = [trail_list[0] + " (WEATHER MODIFIED: Easiest option recommended)"]
    
    return trail_list

def get_safety_tips(terrain, weather, difficulty):
    """Get safety recommendations"""
    tips = [
        "Inform someone of your planned route and return time",
        "Check weather conditions before departure",
        "Carry emergency communication device",
        "Know your limits and turn back if conditions worsen"
    ]
    
    # Terrain-specific tips
    if terrain.lower() == 'rocky':
        tips.extend([
            "Watch for loose rocks and unstable surfaces",
            "Use three points of contact when scrambling",
            "Wear helmet in areas with rockfall risk"
        ])
    elif terrain.lower() == 'snowy':
        tips.extend([
            "Be aware of avalanche conditions",
            "Carry emergency shelter for sudden weather changes",
            "Know signs of hypothermia and frostbite"
        ])
    elif terrain.lower() == 'muddy':
        tips.extend([
            "Test footing carefully on slippery surfaces",
            "Avoid shortcuts through sensitive wetland areas",
            "Be prepared for slower progress"
        ])
    
    # Weather-specific tips
    if weather.lower() == 'stormy':
        tips.extend([
            "Avoid exposed ridges during thunderstorms",
            "Seek shelter if lightning is present",
            "Consider postponing in severe weather"
        ])
    elif weather.lower() == 'foggy':
        tips.extend([
            "Stay on marked trails in low visibility",
            "Use GPS and compass for navigation backup",
            "Make noise to alert others of your presence"
        ])
    
    return tips

def get_timing_recommendations(difficulty, weather):
    """Get timing recommendations"""
    recommendations = []
    
    # Duration-based recommendations
    if difficulty.lower() == 'hard':
        recommendations.extend([
            "Recommended start time: Before 7:00 AM",
            "This is a challenging trek - allow extra time",
            "Plan for potential delays and rest stops"
        ])
    elif difficulty.lower() == 'moderate':
        recommendations.extend([
            "Recommended start time: Before 8:00 AM",
            "Plan for moderate duration with rest breaks"
        ])
    else:
        recommendations.extend([
            "Flexible start time, but avoid peak heat hours in summer"
        ])
    
    # Weather-based timing
    if weather.lower() == 'sunny':
        recommendations.append("Avoid midday sun - start early or late afternoon")
    elif weather.lower() == 'rainy':
        recommendations.append("Monitor weather radar - look for breaks in precipitation")
    elif weather.lower() == 'stormy':
        recommendations.append("Wait for storm to pass completely before starting")
    elif weather.lower() == 'foggy':
        recommendations.append("Wait for fog to lift if visibility is critical")
    
    return recommendations

def get_fallback_gear(terrain, weather, difficulty):
    """Get fallback gear recommendations"""
    gear = [
        "Hiking boots appropriate for terrain",
        "Weather-appropriate clothing layers",
        "First aid kit",
        "Water and hydration system",
        "Navigation tools (map, compass, GPS)",
        "Emergency whistle",
        "Headlamp with extra batteries"
    ]
    
    # Terrain-specific gear
    if terrain.lower() == 'rocky':
        gear.extend(["Sturdy hiking boots with ankle support", "Trekking poles", "Helmet"])
    elif terrain.lower() == 'muddy':
        gear.extend(["Waterproof boots", "Gaiters", "Quick-dry clothing"])
    elif terrain.lower() == 'snowy':
        gear.extend(["Insulated winter boots", "Crampons", "Warm layers", "Emergency shelter"])
    elif terrain.lower() == 'desert':
        gear.extend(["Sun protection (hat, sunscreen)", "Extra water", "Breathable clothing"])
    
    # Weather-specific gear
    if weather.lower() == 'rainy':
        gear.extend(["Waterproof rain jacket", "Rain pants", "Waterproof pack cover"])
    elif weather.lower() == 'windy':
        gear.extend(["Wind-resistant jacket", "Secure hat"])
    elif weather.lower() == 'sunny':
        gear.extend(["Sunscreen SPF 30+", "Sun hat", "Sunglasses"])
    
    return gear

def analyze_weather_conditions(temp, humidity, wind_speed):
    """Analyze weather conditions and provide insights"""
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
    
    return analysis

def process_fallback_query(query):
    """Process query without ML services"""
    response = [
        "I understand you're asking about trek planning.",
        "Here are some general recommendations:",
        "• Plan your route based on your experience level",
        "• Check local conditions and weather forecasts",
        "• Carry appropriate gear for the terrain and weather",
        "• Inform someone of your planned route and return time",
        "• Carry emergency supplies and communication devices"
    ]
    
    query_lower = query.lower()
    
    if 'gear' in query_lower or 'equipment' in query_lower:
        response.extend([
            "",
            "🎒 Essential Gear:",
            "• Appropriate footwear for the terrain",
            "• Weather-appropriate clothing",
            "• Navigation tools (map, compass, GPS)",
            "• First aid kit",
            "• Emergency whistle",
            "• Headlamp",
            "• Sufficient water and food"
        ])
    
    if 'safety' in query_lower or 'danger' in query_lower:
        response.extend([
            "",
            "⚠️ Safety Tips:",
            "• Start early and allow plenty of time",
            "• Check weather conditions before departing",
            "• Know your limits and turn back if needed",
            "• Carry emergency communication device",
            "• Stay on marked trails unless experienced"
        ])
    
    return response

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('DEBUG', 'False').lower() == 'true'
    
    logger.info(f"Starting Trek Planner 2025 Web Application on port {port}")
    logger.info(f"ML Services Available: {ML_AVAILABLE}")
    
    app.run(host='0.0.0.0', port=port, debug=debug)