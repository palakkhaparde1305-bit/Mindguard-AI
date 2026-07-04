import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
import io
import base64
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from models import DailyCheckin
import pandas as pd

def create_wellness_charts(user_id: int, db: Session):
    """Generate wellness charts as base64 images"""
    # Get last 30 days of data
    thirty_days_ago = datetime.now() - timedelta(days=30)
    checkins = db.query(DailyCheckin).filter(
        DailyCheckin.user_id == user_id,
        DailyCheckin.date >= thirty_days_ago
    ).order_by(DailyCheckin.date).all()
    
    if not checkins:
        return None
    
    # Create DataFrame
    data = {
        'date': [c.date for c in checkins],
        'mood': [c.mood for c in checkins],
        'sleep': [c.sleep_hours for c in checkins],
        'stress': [c.stress_level for c in checkins],
        'burnout': [c.burnout_score if c.burnout_score else 50 for c in checkins]
    }
    df = pd.DataFrame(data)
    
    charts = {}
    
    # Mood chart
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(df['date'], df['mood'], marker='o', color='#4CAF50', linewidth=2)
    ax.set_ylim(0, 6)
    ax.set_xlabel('Date')
    ax.set_ylabel('Mood (1-5)')
    ax.set_title('Mood Trend - Last 30 Days')
    ax.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    charts['mood'] = fig_to_base64(fig)
    plt.close()
    
    # Burnout score chart
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.fill_between(df['date'], df['burnout'], alpha=0.3, color='#FF5722')
    ax.plot(df['date'], df['burnout'], marker='s', color='#FF5722', linewidth=2)
    ax.set_ylim(0, 100)
    ax.set_xlabel('Date')
    ax.set_ylabel('Burnout Score')
    ax.set_title('Burnout Risk Trend')
    ax.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    charts['burnout'] = fig_to_base64(fig)
    plt.close()
    
    # Sleep vs Stress chart
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.scatter(df['sleep'], df['stress'], alpha=0.6, s=50, color='#2196F3')
    ax.set_xlabel('Sleep Hours')
    ax.set_ylabel('Stress Level')
    ax.set_title('Sleep vs Stress Correlation')
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    charts['sleep_stress'] = fig_to_base64(fig)
    plt.close()
    
    return charts

def fig_to_base64(fig):
    """Convert matplotlib figure to base64 string"""
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=100, bbox_inches='tight')
    buf.seek(0)
    img_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')
    buf.close()
    return img_base64

def calculate_weekly_summary(user_id: int, db: Session):
    """Calculate weekly wellness summary"""
    week_ago = datetime.now() - timedelta(days=7)
    checkins = db.query(DailyCheckin).filter(
        DailyCheckin.user_id == user_id,
        DailyCheckin.date >= week_ago
    ).all()
    
    if not checkins:
        return None
    
    avg_mood = sum(c.mood for c in checkins) / len(checkins)
    avg_sleep = sum(c.sleep_hours for c in checkins) / len(checkins)
    avg_stress = sum(c.stress_level for c in checkins) / len(checkins)
    avg_burnout = sum(c.burnout_score or 50 for c in checkins) / len(checkins)
    
    return {
        'days_checked': len(checkins),
        'avg_mood': round(avg_mood, 1),
        'avg_sleep': round(avg_sleep, 1),
        'avg_stress': round(avg_stress, 1),
        'avg_burnout': round(avg_burnout, 1),
        'best_mood': max(c.mood for c in checkins),
        'worst_mood': min(c.mood for c in checkins),
    }