import json
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from models import DailyCheckin, User
import random

class WellnessAI:
    def __init__(self):
        self.model = "rule-based"  # No external LLM needed
        print(f"✅ WellnessAI initialized with rule-based engine")
    
    def analyze_burnout(self, checkin_data):
        """Analyze burnout risk based on checkin data"""
        mood = checkin_data.get('mood', 3)
        sleep = checkin_data.get('sleep_hours', 7)
        work_hours = checkin_data.get('work_hours', 8)
        exercise = checkin_data.get('exercise_minutes', 30)
        stress = checkin_data.get('stress_level', 3)
        screen_time = checkin_data.get('screen_time', 5)
        journal = checkin_data.get('journal', '')
        
        # Calculate burnout score (0-100)
        score = 0
        
        # Mood impact (1-5, lower is worse)
        mood_impact = (5 - mood) * 5
        score += mood_impact
        
        # Sleep impact (ideal: 7-9 hours)
        if sleep < 6:
            sleep_impact = (6 - sleep) * 5
        elif sleep > 10:
            sleep_impact = (sleep - 10) * 3
        else:
            sleep_impact = 0
        score += sleep_impact
        
        # Work hours impact
        if work_hours > 10:
            work_impact = (work_hours - 10) * 3
        elif work_hours < 4:
            work_impact = (4 - work_hours) * 2
        else:
            work_impact = 0
        score += work_impact
        
        # Exercise impact (ideal: 30-60 min)
        if exercise < 20:
            exercise_impact = (20 - exercise) * 0.5
        else:
            exercise_impact = 0
        score += exercise_impact
        
        # Stress impact (1-5, higher is worse)
        stress_impact = (stress - 1) * 5
        score += stress_impact
        
        # Screen time impact (ideal: < 4 hours leisure)
        if screen_time > 6:
            screen_impact = (screen_time - 6) * 2
        else:
            screen_impact = 0
        score += screen_impact
        
        # Cap at 100
        score = min(100, score)
        
        # Determine risk level
        if score < 25:
            level = "Low"
            color = "success"
        elif score < 50:
            level = "Moderate"
            color = "warning"
        elif score < 75:
            level = "High"
            color = "warning"
        else:
            level = "Critical"
            color = "danger"
        
        return {
            'score': round(score, 1),
            'level': level,
            'color': color,
            'details': {
                'mood': mood_impact,
                'sleep': sleep_impact,
                'work_hours': work_impact,
                'exercise': exercise_impact,
                'stress': stress_impact,
                'screen_time': screen_impact
            }
        }

    def get_recommendations(self, checkin_data, db: Session, user_id: int):
        """Generate personalized recommendations using rule-based engine"""
        burnout = self.analyze_burnout(checkin_data)
        score = burnout['score']
        level = burnout['level']
        
        # Get user info
        user = db.query(User).filter(User.id == user_id).first()
        
        # Get historical data
        history = db.query(DailyCheckin).filter(
            DailyCheckin.user_id == user_id
        ).order_by(DailyCheckin.date.desc()).limit(7).all()
        
        # Generate rule-based recommendations
        recommendations = self.get_rule_based_recommendations(checkin_data, score, level, history)
        
        return {
            'burnout': burnout,
            'recommendations': recommendations,
            'history_count': len(history)
        }

    def get_rule_based_recommendations(self, data, score, level, history):
        """Generate recommendations based on rules"""
        recs = []
        
        # Sleep recommendations
        sleep = data.get('sleep_hours', 7)
        if sleep < 6:
            recs.append("🛌 **Prioritize sleep**: You're getting less than 6 hours. Aim for 7-9 hours. Try setting a consistent bedtime routine and avoid screens 30 minutes before bed.")
        elif sleep < 7:
            recs.append("🛌 **Improve sleep quality**: You're close to the ideal 7-9 hours. Consider a relaxing bedtime routine to improve sleep quality.")
        elif sleep > 10:
            recs.append("🛌 **Monitor sleep**: You're sleeping more than 10 hours. While rest is good, excessive sleep might indicate fatigue or other concerns.")
        else:
            recs.append("🛌 **Great sleep habits**: You're getting optimal sleep! Keep maintaining your consistent sleep schedule.")
        
        # Mood recommendations
        mood = data.get('mood', 3)
        if mood <= 2:
            recs.append("😊 **Boost your mood**: Your mood is low today. Consider doing something you enjoy, connecting with a friend, or practicing gratitude journaling.")
        elif mood <= 3:
            recs.append("😊 **Maintain positive habits**: Your mood is moderate. Small acts of kindness, exercise, or a hobby can help lift your spirits.")
        else:
            recs.append("😊 **Keep the positivity**: Your mood is great! Share your positive energy with others and practice activities that bring you joy.")
        
        # Stress recommendations
        stress = data.get('stress_level', 3)
        if stress >= 4:
            recs.append("🧘 **Manage stress**: Your stress level is high. Try deep breathing (5-5-5 technique), take short breaks, or practice mindfulness meditation.")
        elif stress >= 3:
            recs.append("🧘 **Reduce stress gradually**: Your stress is moderate. Consider scheduling regular breaks, light exercise, or a relaxing hobby.")
        else:
            recs.append("🧘 **Great stress management**: You're keeping stress in check! Continue using your coping strategies.")
        
        # Exercise recommendations
        exercise = data.get('exercise_minutes', 30)
        if exercise < 20:
            recs.append("🏃 **Increase physical activity**: You're getting less than 20 minutes of exercise. Even a 15-minute walk can boost your mood and energy.")
        elif exercise < 30:
            recs.append("🏃 **Build exercise habits**: You're close to 30 minutes. Try adding a short walk or stretching session to reach the daily recommendation.")
        else:
            recs.append("🏃 **Excellent exercise routine**: You're meeting the daily exercise recommendation! Keep it up.")
        
        # Work hours recommendations
        work = data.get('work_hours', 8)
        if work > 10:
            recs.append("⏰ **Set work boundaries**: You're working over 10 hours. Remember, sustainable productivity needs rest. Consider delegating or prioritizing tasks.")
        elif work > 9:
            recs.append("⏰ **Balance work and rest**: Your work hours are high. Make sure to take regular breaks and disconnect after work.")
        else:
            recs.append("⏰ **Good work-life balance**: You're maintaining healthy work hours. Keep setting boundaries to prevent burnout.")
        
        # Screen time recommendations
        screen = data.get('screen_time', 5)
        if screen > 6:
            recs.append("📱 **Reduce screen time**: You're spending over 6 hours on screens. Take regular eye breaks, practice the 20-20-20 rule, and consider a digital sunset.")
        elif screen > 4:
            recs.append("📱 **Monitor screen usage**: Your screen time is moderate. Consider scheduled breaks and screen-free activities.")
        else:
            recs.append("📱 **Healthy screen habits**: You're managing screen time well! Continue balancing digital and offline activities.")
        
        # Water intake recommendations
        water = data.get('water_intake', 4)
        if water < 6:
            recs.append("💧 **Stay hydrated**: Aim for 8 glasses of water daily. Try carrying a water bottle or setting reminders.")
        else:
            recs.append("💧 **Great hydration**: You're staying well-hydrated! Keep it up for optimal health.")
        
        # High burnout score recommendations
        if score > 60:
            recs.append("⚠️ **Your burnout score is elevated**: Consider taking a mental health day, talking to a professional, or practicing self-care activities.")
            recs.append("🫂 **Reach out**: Connect with friends, family, or a support group. You don't have to face challenges alone.")
        
        # Journal-based recommendations
        journal = data.get('journal', '')
        if journal and len(journal) > 50:
            recs.append("✍️ **Keep journaling**: Your journal entry shows reflection. Continue this practice to process emotions and track your growth.")
        elif not journal:
            recs.append("✍️ **Try journaling**: Writing down your thoughts can help reduce stress and improve mental clarity. Even a few sentences help.")
        
        # Historical trends
        if history and len(history) >= 3:
            avg_mood = sum(c.mood for c in history) / len(history)
            if mood < avg_mood - 1:
                recs.append("📉 **Mood decline detected**: Your mood is lower than usual. Consider what might have changed and reach out for support if needed.")
            elif mood > avg_mood + 1:
                recs.append("📈 **Mood improvement**: Your mood is better than usual! Reflect on what contributed to this positive change.")
        
        # If no recommendations, add general ones
        if not recs:
            recs.append("🌟 **You're doing great!** Keep maintaining healthy habits and listen to your body's needs.")
            recs.append("💪 **Stay mindful**: Practice daily gratitude, connect with loved ones, and make time for activities you enjoy.")
        
        # Add a closing positive note
        recs.append("\n---\n💙 *Remember: Mental health is a journey, not a destination. Every small step counts!*")
        
        return "\n\n".join(recs)

    def chat(self, user_message, user_id, db: Session):
        """Chat with the wellness AI using rule-based responses"""
        # Get user info
        user = db.query(User).filter(User.id == user_id).first()
        
        # Get recent checkins for context
        recent_checkins = db.query(DailyCheckin).filter(
            DailyCheckin.user_id == user_id
        ).order_by(DailyCheckin.date.desc()).limit(3).all()
        
        # Generate context-aware response
        return self.get_rule_based_chat_response(user_message, recent_checkins)

    def get_rule_based_chat_response(self, message, recent_checkins=None):
        """Generate chat responses based on rules and context"""
        message_lower = message.lower()
        
        # Check for stress/anxiety related messages
        if any(word in message_lower for word in ['stress', 'anxiety', 'worry', 'overwhelm', 'pressure']):
            return self._get_stress_response(message_lower)
        
        # Sleep related messages
        elif any(word in message_lower for word in ['sleep', 'tired', 'exhausted', 'insomnia', 'can\'t sleep']):
            return self._get_sleep_response(message_lower)
        
        # Work/study related messages
        elif any(word in message_lower for word in ['work', 'study', 'pressure', 'deadline', 'workload']):
            return self._get_work_response(message_lower)
        
        # Sad/depressed related messages
        elif any(word in message_lower for word in ['sad', 'depress', 'lonely', 'hopeless', 'down']):
            return self._get_sad_response(message_lower)
        
        # Exercise related messages
        elif any(word in message_lower for word in ['exercise', 'workout', 'gym', 'walk', 'run', 'active']):
            return self._get_exercise_response(message_lower)
        
        # Food/diet related messages
        elif any(word in message_lower for word in ['eat', 'food', 'diet', 'hungry', 'nutrition']):
            return self._get_nutrition_response(message_lower)
        
        # Motivation related messages
        elif any(word in message_lower for word in ['motivate', 'encourage', 'inspire', 'tired of', 'give up']):
            return self._get_motivation_response()
        
        # Gratitude/positivity
        elif any(word in message_lower for word in ['grateful', 'thankful', 'happy', 'bless']):
            return self._get_gratitude_response()
        
        # General wellness check
        elif any(word in message_lower for word in ['how are you', 'hello', 'hi', 'hey', 'good morning', 'good evening']):
            return self._get_greeting_response()
        
        # Default response
        else:
            return self._get_default_response(message_lower)

    def _get_stress_response(self, message):
        responses = [
            """I understand you're feeling stressed. Here are some techniques that might help right now:

**🌿 Quick Stress Relief:**
• Take 5 deep breaths (inhale for 4, hold for 4, exhale for 4)
• Step away from your screen for 5 minutes
• Try the 5-4-3-2-1 grounding technique (find 5 things you see, 4 you can touch, 3 you hear, 2 you smell, 1 you taste)
• Write down 3 things you're grateful for right now

**💆 Long-term Stress Management:**
• Practice mindfulness or meditation daily
• Set boundaries between work and rest
• Exercise regularly (even a walk helps)
• Get enough sleep (7-9 hours)

Would you like more specific strategies or to talk about what's causing your stress?""",
            
            """I hear that you're feeling stressed. It's completely normal to feel this way sometimes.

**Here are some immediate strategies:**
• Take a break - even 5 minutes can help
• Drink some water and stretch
• Focus on what you can control right now
• Break big tasks into smaller, manageable steps

**Remember:** Stress is temporary, and you have the strength to get through this. What would help you feel better right now?"""
        ]
        return random.choice(responses)

    def _get_sleep_response(self, message):
        responses = [
            """Quality sleep is essential for your wellbeing. Here are evidence-based tips:

**🌙 Sleep Hygiene Tips:**
• Stick to a consistent sleep schedule (even on weekends!)
• Create a relaxing bedtime routine (reading, gentle stretching, or meditation)
• Keep your bedroom cool, dark, and quiet
• Avoid screens (phone, TV, computer) 30-60 minutes before bed
• Limit caffeine after 2 PM
• Try the 4-7-8 breathing technique: inhale 4 sec, hold 7 sec, exhale 8 sec

**📊 What's your current sleep pattern like?** I can provide more tailored advice if you share more details.""",
            
            """I'm sorry to hear you're struggling with sleep. It can be really frustrating.

**Some gentle suggestions:**
• If you can't sleep after 20 minutes, get up and do something relaxing in dim light
• Keep a consistent wake-up time, even if you slept poorly
• Get sunlight exposure early in the day to help regulate your sleep-wake cycle
• Consider a sleep journal to identify patterns

Remember, one bad night won't harm your health - but chronic sleep issues deserve attention. How many hours of sleep are you typically getting?"""
        ]
        return random.choice(responses)

    def _get_work_response(self, message):
        responses = [
            """Work-life balance is crucial for preventing burnout. Here are strategies that work:

**⚖️ Balance Strategies:**
• Set clear boundaries - define your work hours and stick to them
• Take short breaks every 90 minutes (stand up, stretch, walk)
• Prioritize your tasks using the Eisenhower Matrix (urgent vs. important)
• Learn to say "no" to non-essential commitments
• Schedule your most challenging work when you have the most energy
• Remember: rest improves productivity

**What specific challenges are you facing at work?** I'd love to help you develop a plan."""
        ]
        return random.choice(responses)

    def _get_sad_response(self, message):
        responses = [
            """I'm here for you, and I want you to know that you're not alone. 

**💙 When you're feeling down, remember:**
• It's okay to not be okay - your feelings are valid
• Reach out to someone you trust (friend, family, or professional)
• Do something small that brings you comfort or joy
• Practice self-compassion - be as kind to yourself as you would be to a friend
• Consider professional support if these feelings persist

**🌱 Small steps that can help:**
• Write down one thing you're grateful for today
• Take a short walk outside
• Listen to music that lifts your mood
• Eat a nourishing meal

Would you like to talk more about what's on your mind?""",
            
            """I can see you're going through a difficult time. Please remember that your feelings are valid and you matter.

**Here are some things that might help:**
• Connect with someone - isolation can make things feel worse
• Do one small thing you enjoy, even if you don't feel like it
• Practice grounding exercises to stay present
• Be patient with yourself - healing takes time

**If you're in crisis:** 
• Reach out to a crisis line in your area
• Talk to a trusted person
• Visit your nearest emergency room

You're not alone in this. What would be most helpful for you right now?"""
        ]
        return random.choice(responses)

    def _get_exercise_response(self, message):
        return """Exercise is a powerful tool for mental health! Here's how to make the most of it:

**🏃‍♀️ Benefits of Exercise for Mental Health:**
• Reduces stress and anxiety
• Improves mood and self-esteem
• Boosts energy and sleep quality
• Releases endorphins (nature's mood boosters)

**💪 Tips for Staying Active:**
• Start small - even 10-15 minutes is beneficial
• Choose activities you enjoy - it's not a punishment!
• Find an exercise buddy for accountability
• Mix it up (walking, yoga, strength training, dancing)
• Schedule it like any other important appointment

What type of exercise do you enjoy most? I can help you create a sustainable routine!"""

    def _get_nutrition_response(self, message):
        return """Good nutrition supports both physical and mental health:

**🥗 Brain-Boosting Foods:**
• Omega-3s (salmon, walnuts, flaxseeds) for brain health
• Complex carbs (oats, quinoa, sweet potatoes) for steady energy
• Leafy greens (spinach, kale) rich in mood-supporting nutrients
• Fermented foods (yogurt, kimchi) for gut health
• Dark chocolate in moderation (75%+ cocoa)

**💧 Hydration Tips:**
• Aim for 8 glasses of water daily
• Eat water-rich foods (cucumbers, watermelon, celery)
• Start your day with a glass of water
• Limit caffeine and sugary drinks

What does your typical diet look like? Small changes can make a big difference!"""

    def _get_motivation_response(self):
        return """You've got this! Here's some encouragement to keep going:

**💪 Remember:**
• Progress, not perfection, is what matters
• Every small step forward is still progress
• You've overcome challenges before - you can do it again
• Your best is good enough

**🌟 Today's Mini-Mission:**
• Write down 3 things you achieved today (even small things count!)
• Take one small step toward a goal you've been putting off
• Be kind to yourself - you're doing your best

What's one thing you're proud of today?"""

    def _get_gratitude_response(self):
        return """Practicing gratitude is a wonderful habit! Here's why it works:

**💛 Benefits of Gratitude:**
• Improves mood and life satisfaction
• Reduces stress and anxiety
• Strengthens relationships
• Increases resilience

**📝 Try This:**
• Write down 3 good things that happened today
• Send a thank-you message to someone you appreciate
• Notice the small joys in your day (a sunny day, a good coffee, a kind gesture)

You're already taking positive steps by focusing on gratitude - keep it up!"""

    def _get_greeting_response(self):
        greetings = [
            "Hello! I'm MindGuard, your wellness assistant. How can I support your mental health today?",
            "Hi there! It's great to hear from you. What's on your mind today?",
            "Hey! I'm here to help with your wellness journey. What would you like to talk about?",
            "Good to see you! Whether you're feeling great or going through challenges, I'm here for you."
        ]
        return random.choice(greetings)

    def _get_default_response(self, message):
        responses = [
            "That's an interesting topic. Could you tell me more about what you're thinking or feeling?",
            "Thank you for sharing. How does that affect your daily life or wellbeing?",
            "I appreciate you opening up. What would be most helpful for you to explore right now?",
            "That sounds important to you. Let's break it down - what's the main concern or feeling you're having?",
            "I'm here to listen and support you. Can you share a bit more about what's going on?"
        ]
        return random.choice(responses)