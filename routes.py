from fastapi import APIRouter, Depends, HTTPException, Request, Form, status
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional
import json
import os

from database import get_db
from models import User, DailyCheckin, ChatHistory
from auth import (
    get_current_user,
    authenticate_user,
    create_access_token,
    get_password_hash,
    ACCESS_TOKEN_EXPIRE_MINUTES,
)
from ai import WellnessAI
from utils import create_wellness_charts, calculate_weekly_summary

router = APIRouter()
wellness_ai = WellnessAI()

# ==================== HOME PAGE ====================
HOME_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MindGuard - AI Wellness Assistant</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.2/css/all.min.css">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; min-height: 100vh; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
        .navbar { background: rgba(255,255,255,0.95) !important; backdrop-filter: blur(10px); box-shadow: 0 2px 20px rgba(0,0,0,0.1); }
        .navbar-brand { font-weight: 700; color: #6C63FF !important; font-size: 1.5rem; }
        .navbar-brand i { margin-right: 10px; }
        .nav-link { color: #4a5568 !important; font-weight: 500; }
        .nav-link:hover { color: #6C63FF !important; }
        .hero { padding: 80px 0 60px; text-align: center; color: white; }
        .hero h1 { font-size: 3.5rem; font-weight: 700; margin-bottom: 20px; }
        .hero p { font-size: 1.2rem; opacity: 0.9; max-width: 600px; margin: 0 auto 30px; }
        .btn-primary { background: linear-gradient(135deg, #6C63FF 0%, #5A52D5 100%); border: none; padding: 12px 30px; border-radius: 50px; font-weight: 600; color: white; text-decoration: none; display: inline-block; transition: all 0.3s ease; }
        .btn-primary:hover { transform: translateY(-2px); box-shadow: 0 10px 20px rgba(108,99,255,0.3); color: white; }
        .btn-outline-light { border: 2px solid white; padding: 12px 30px; border-radius: 50px; font-weight: 600; color: white; text-decoration: none; display: inline-block; transition: all 0.3s ease; }
        .btn-outline-light:hover { background: white; color: #764ba2; }
        .features-section { padding: 60px 0; }
        .feature-card { background: white; border: none; border-radius: 20px; padding: 30px; text-align: center; box-shadow: 0 10px 40px rgba(0,0,0,0.1); transition: all 0.3s ease; height: 100%; }
        .feature-card:hover { transform: translateY(-10px); box-shadow: 0 20px 60px rgba(0,0,0,0.15); }
        .feature-icon { width: 70px; height: 70px; border-radius: 50%; background: linear-gradient(135deg, #6C63FF 0%, #5A52D5 100%); color: white; display: flex; align-items: center; justify-content: center; font-size: 2rem; margin: 0 auto 20px; }
        .feature-card h4 { color: #2d3748; margin-bottom: 15px; }
        .feature-card p { color: #718096; margin-bottom: 0; }
        .footer { background: rgba(0,0,0,0.2); color: rgba(255,255,255,0.8); padding: 30px 0; text-align: center; margin-top: 40px; }
        .text-gradient { background: linear-gradient(135deg, #6C63FF 0%, #FF6584 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; }
        @media (max-width: 768px) { .hero h1 { font-size: 2.5rem; } .hero { padding: 60px 0 40px; } }
    </style>
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-light sticky-top">
        <div class="container">
            <a class="navbar-brand" href="/"><i class="fas fa-brain"></i> MindGuard</a>
            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                <span class="navbar-toggler-icon"></span>
            </button>
            <div class="collapse navbar-collapse" id="navbarNav">
                <ul class="navbar-nav ms-auto">
                    <li class="nav-item"><a class="nav-link" href="/login"><i class="fas fa-sign-in-alt"></i> Login</a></li>
                    <li class="nav-item"><a class="nav-link btn btn-primary text-white ms-2" href="/register"><i class="fas fa-user-plus"></i> Register</a></li>
                </ul>
            </div>
        </div>
    </nav>
    <div class="hero">
        <div class="container">
            <div class="row justify-content-center">
                <div class="col-lg-8">
                    <h1><i class="fas fa-brain text-gradient"></i> MindGuard</h1>
                    <p>Your AI-powered wellness companion. Monitor your mental health, detect burnout early, and get personalized support.</p>
                    <div>
                        <a href="/register" class="btn btn-primary me-2"><i class="fas fa-user-plus"></i> Get Started</a>
                        <a href="/login" class="btn btn-outline-light"><i class="fas fa-sign-in-alt"></i> Login</a>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <div class="features-section">
        <div class="container">
            <div class="row g-4">
                <div class="col-md-4">
                    <div class="feature-card">
                        <div class="feature-icon"><i class="fas fa-clipboard-check"></i></div>
                        <h4>Daily Check-ins</h4>
                        <p>Track your mood, sleep, stress, and more with quick daily check-ins.</p>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="feature-card">
                        <div class="feature-icon"><i class="fas fa-robot"></i></div>
                        <h4>AI Assistant</h4>
                        <p>Get personalized recommendations and support from your AI wellness coach.</p>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="feature-card">
                        <div class="feature-icon"><i class="fas fa-chart-line"></i></div>
                        <h4>Burnout Analysis</h4>
                        <p>Early detection of burnout risks with visual reports and insights.</p>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <div class="footer">
        <div class="container">
            <p class="mb-0"><i class="fas fa-heart text-danger"></i> Made with care for mental wellness</p>
            <small>MindGuard v1.0 | Powered by AI</small>
        </div>
    </div>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
"""

# ==================== LOGIN PAGE ====================
LOGIN_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Login - MindGuard</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.2/css/all.min.css">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; min-height: 100vh; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); display: flex; align-items: center; justify-content: center; }
        .login-card { background: white; border-radius: 20px; padding: 40px; box-shadow: 0 20px 60px rgba(0,0,0,0.3); width: 100%; max-width: 420px; }
        .login-card h3 { color: #2d3748; margin-bottom: 30px; text-align: center; }
        .login-card h3 i { color: #6C63FF; margin-right: 10px; }
        .form-control { border-radius: 12px; padding: 12px 18px; border: 2px solid #e2e8f0; transition: all 0.3s ease; }
        .form-control:focus { border-color: #6C63FF; box-shadow: 0 0 0 3px rgba(108,99,255,0.1); }
        .btn-primary { background: linear-gradient(135deg, #6C63FF 0%, #5A52D5 100%); border: none; border-radius: 50px; padding: 12px; font-weight: 600; width: 100%; transition: all 0.3s ease; }
        .btn-primary:hover { transform: translateY(-2px); box-shadow: 0 10px 20px rgba(108,99,255,0.3); }
        .alert { border-radius: 12px; }
        .back-link { color: #6C63FF; text-decoration: none; font-weight: 600; }
        .back-link:hover { text-decoration: underline; }
    </style>
</head>
<body>
    <div class="login-card">
        <h3><i class="fas fa-sign-in-alt"></i> Welcome Back</h3>
        {error_html}
        <form action="/login" method="post">
            <div class="mb-3">
                <label class="form-label fw-semibold">Username</label>
                <input type="text" class="form-control" name="username" placeholder="Enter your username" required>
            </div>
            <div class="mb-4">
                <label class="form-label fw-semibold">Password</label>
                <input type="password" class="form-control" name="password" placeholder="Enter your password" required>
            </div>
            <button type="submit" class="btn btn-primary"><i class="fas fa-sign-in-alt"></i> Login</button>
        </form>
        <p class="text-center mt-3 text-muted">Don't have an account? <a href="/register" class="back-link">Register</a></p>
        <p class="text-center mt-2"><a href="/" class="back-link"><i class="fas fa-home"></i> Home</a></p>
    </div>
</body>
</html>
"""

# ==================== REGISTER PAGE ====================
REGISTER_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Register - MindGuard</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.2/css/all.min.css">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; min-height: 100vh; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); display: flex; align-items: center; justify-content: center; padding: 20px; }
        .register-card { background: white; border-radius: 20px; padding: 40px; box-shadow: 0 20px 60px rgba(0,0,0,0.3); width: 100%; max-width: 440px; }
        .register-card h3 { color: #2d3748; margin-bottom: 30px; text-align: center; }
        .register-card h3 i { color: #6C63FF; margin-right: 10px; }
        .form-control { border-radius: 12px; padding: 12px 18px; border: 2px solid #e2e8f0; transition: all 0.3s ease; }
        .form-control:focus { border-color: #6C63FF; box-shadow: 0 0 0 3px rgba(108,99,255,0.1); }
        .btn-primary { background: linear-gradient(135deg, #6C63FF 0%, #5A52D5 100%); border: none; border-radius: 50px; padding: 12px; font-weight: 600; width: 100%; transition: all 0.3s ease; }
        .btn-primary:hover { transform: translateY(-2px); box-shadow: 0 10px 20px rgba(108,99,255,0.3); }
        .alert { border-radius: 12px; }
        .back-link { color: #6C63FF; text-decoration: none; font-weight: 600; }
        .back-link:hover { text-decoration: underline; }
        .password-hint { font-size: 0.85rem; color: #718096; margin-top: 5px; }
    </style>
</head>
<body>
    <div class="register-card">
        <h3><i class="fas fa-user-plus"></i> Create Account</h3>
        {error_html}
        <form action="/register" method="post">
            <div class="mb-3">
                <label class="form-label fw-semibold">Username</label>
                <input type="text" class="form-control" name="username" placeholder="Choose a username" required>
            </div>
            <div class="mb-3">
                <label class="form-label fw-semibold">Email</label>
                <input type="email" class="form-control" name="email" placeholder="Enter your email" required>
            </div>
            <div class="mb-3">
                <label class="form-label fw-semibold">Full Name (Optional)</label>
                <input type="text" class="form-control" name="full_name" placeholder="Your full name">
            </div>
            <div class="mb-4">
                <label class="form-label fw-semibold">Password</label>
                <input type="password" class="form-control" name="password" placeholder="Create a password" required minlength="6">
                <div class="password-hint">Password must be at least 6 characters.</div>
            </div>
            <button type="submit" class="btn btn-primary"><i class="fas fa-user-plus"></i> Create Account</button>
        </form>
        <p class="text-center mt-3 text-muted">Already have an account? <a href="/login" class="back-link">Login</a></p>
        <p class="text-center mt-2"><a href="/" class="back-link"><i class="fas fa-home"></i> Home</a></p>
    </div>
</body>
</html>
"""

# ==================== ROUTES ====================

@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return HTMLResponse(content=HOME_PAGE)

@router.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return HTMLResponse(content=REGISTER_PAGE.replace("{error_html}", ""))

@router.post("/register")
async def register(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    full_name: str = Form(None),
    db: Session = Depends(get_db)
):
    existing_user = db.query(User).filter(
        (User.username == username) | (User.email == email)
    ).first()
    
    if existing_user:
        error_html = '<div class="alert alert-danger alert-dismissible fade show" role="alert">Username or email already registered<button type="button" class="btn-close" data-bs-dismiss="alert"></button></div>'
        return HTMLResponse(content=REGISTER_PAGE.replace("{error_html}", error_html))
    
    hashed_password = get_password_hash(password)
    user = User(
        username=username,
        email=email,
        hashed_password=hashed_password,
        full_name=full_name
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)

@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return HTMLResponse(content=LOGIN_PAGE.replace("{error_html}", ""))

@router.post("/login")
async def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = authenticate_user(db, username, password)
    if not user:
        error_html = '<div class="alert alert-danger alert-dismissible fade show" role="alert">Invalid username or password<button type="button" class="btn-close" data-bs-dismiss="alert"></button></div>'
        return HTMLResponse(content=LOGIN_PAGE.replace("{error_html}", error_html))
    
    token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(data={"sub": user.username}, expires_delta=token_expires)
    response = RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    is_production = os.getenv("ENVIRONMENT") == "production"
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        max_age=int(token_expires.total_seconds()),
        secure=is_production,   # only sent over HTTPS in production (Render terminates TLS for you)
        samesite="lax",
    )
    return response

@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    today = datetime.now().date()
    today_start = datetime(today.year, today.month, today.day)
    today_checkin = db.query(DailyCheckin).filter(
        DailyCheckin.user_id == current_user.id,
        DailyCheckin.date >= today_start
    ).first()
    
    weekly_summary = calculate_weekly_summary(current_user.id, db)
    recent_checkins = db.query(DailyCheckin).filter(
        DailyCheckin.user_id == current_user.id
    ).order_by(DailyCheckin.date.desc()).limit(7).all()
    
    # Build recent checkins table
    recent_html = ""
    for c in recent_checkins:
        mood_stars = "".join(["⭐" for _ in range(c.mood)])
        stress_icons = "".join(["🔥" for _ in range(c.stress_level)])
        badge_class = "bg-success" if c.burnout_score < 25 else "bg-warning" if c.burnout_score < 50 else "bg-danger"
        recent_html += f"""
        <tr>
            <td>{c.date.strftime('%Y-%m-%d')}</td>
            <td>{mood_stars}</td>
            <td>{c.sleep_hours}h</td>
            <td>{stress_icons}</td>
            <td><span class="badge {badge_class}">{c.burnout_score:.1f}%</span></td>
        </tr>
        """
    
    checkin_button = '<a href="/checkin" class="btn btn-primary"><i class="fas fa-clipboard-check"></i> Check-in Today</a>' if not today_checkin else f'<span class="badge bg-success fs-6 p-2"><i class="fas fa-check-circle"></i> Checked in today</span>'
    
    stats_html = ""
    if weekly_summary:
        stats_html = f"""
        <div class="row g-4">
            <div class="col-md-3 col-6">
                <div class="stat-card">
                    <div class="stat-number">{weekly_summary['avg_mood']}</div>
                    <div class="stat-label">Avg Mood</div>
                    <small class="text-muted">(1-5)</small>
                </div>
            </div>
            <div class="col-md-3 col-6">
                <div class="stat-card">
                    <div class="stat-number">{weekly_summary['avg_sleep']}h</div>
                    <div class="stat-label">Avg Sleep</div>
                    <small class="text-muted">per night</small>
                </div>
            </div>
            <div class="col-md-3 col-6">
                <div class="stat-card">
                    <div class="stat-number">{weekly_summary['avg_stress']}</div>
                    <div class="stat-label">Avg Stress</div>
                    <small class="text-muted">(1-5)</small>
                </div>
            </div>
            <div class="col-md-3 col-6">
                <div class="stat-card">
                    <div class="stat-number">{weekly_summary['avg_burnout']}%</div>
                    <div class="stat-label">Burnout Risk</div>
                    <small class="text-muted">weekly average</small>
                </div>
            </div>
        </div>
        """
    else:
        stats_html = """
        <div class="text-center py-5">
            <i class="fas fa-clipboard-check" style="font-size: 4rem; color: #cbd5e0;"></i>
            <h4 class="mt-3">Start tracking your wellness!</h4>
            <p class="text-muted">Complete your first daily check-in to see insights.</p>
            <a href="/checkin" class="btn btn-primary"><i class="fas fa-clipboard-check"></i> Start Check-in</a>
        </div>
        """
    
    recent_table = f"""
    <div class="mt-4">
        <div class="card">
            <div class="card-header bg-white">
                <h5 class="mb-0"><i class="fas fa-history text-primary"></i> Recent Check-ins</h5>
            </div>
            <div class="card-body">
                <div class="table-responsive">
                    <table class="table table-hover">
                        <thead>
                            <tr>
                                <th>Date</th>
                                <th>Mood</th>
                                <th>Sleep</th>
                                <th>Stress</th>
                                <th>Burnout Score</th>
                            </tr>
                        </thead>
                        <tbody>
                            {recent_html}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>
    """ if recent_checkins else ""
    
    return HTMLResponse(content=f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Dashboard - MindGuard</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.2/css/all.min.css">
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{ background: #f8fafc; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }}
            .navbar {{ background: white !important; box-shadow: 0 2px 20px rgba(0,0,0,0.08); }}
            .navbar-brand {{ font-weight: 700; color: #6C63FF !important; font-size: 1.5rem; }}
            .navbar-brand i {{ margin-right: 10px; }}
            .nav-link {{ color: #4a5568 !important; font-weight: 500; }}
            .nav-link:hover {{ color: #6C63FF !important; }}
            .dashboard-header {{ background: white; padding: 30px 0; border-bottom: 1px solid #e2e8f0; }}
            .dashboard-header h2 {{ color: #2d3748; }}
            .stat-card {{ background: white; border: none; border-radius: 16px; padding: 25px; text-align: center; box-shadow: 0 2px 10px rgba(0,0,0,0.05); transition: all 0.3s ease; }}
            .stat-card:hover {{ transform: translateY(-5px); box-shadow: 0 10px 30px rgba(0,0,0,0.1); }}
            .stat-number {{ font-size: 2.5rem; font-weight: 700; color: #6C63FF; }}
            .stat-label {{ color: #718096; font-size: 0.9rem; margin-top: 5px; }}
            .btn-primary {{ background: linear-gradient(135deg, #6C63FF 0%, #5A52D5 100%); border: none; border-radius: 50px; padding: 12px 30px; font-weight: 600; transition: all 0.3s ease; }}
            .btn-primary:hover {{ transform: translateY(-2px); box-shadow: 0 10px 20px rgba(108,99,255,0.3); }}
            .card {{ border: none; border-radius: 20px; box-shadow: 0 2px 20px rgba(0,0,0,0.06); }}
            .card-header {{ background: white; border-bottom: 1px solid #e2e8f0; border-radius: 20px 20px 0 0 !important; }}
        </style>
    </head>
    <body>
        <nav class="navbar navbar-expand-lg navbar-light">
            <div class="container">
                <a class="navbar-brand" href="/"><i class="fas fa-brain"></i> MindGuard</a>
                <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                    <span class="navbar-toggler-icon"></span>
                </button>
                <div class="collapse navbar-collapse" id="navbarNav">
                    <ul class="navbar-nav ms-auto">
                        <li class="nav-item"><a class="nav-link" href="/dashboard"><i class="fas fa-chart-line"></i> Dashboard</a></li>
                        <li class="nav-item"><a class="nav-link" href="/checkin"><i class="fas fa-clipboard-check"></i> Check-in</a></li>
                        <li class="nav-item"><a class="nav-link" href="/chatbot"><i class="fas fa-robot"></i> AI Chat</a></li>
                        <li class="nav-item"><a class="nav-link" href="/report"><i class="fas fa-file-alt"></i> Report</a></li>
                        <li class="nav-item"><a class="nav-link" href="/settings"><i class="fas fa-cog"></i> Settings</a></li>
                        <li class="nav-item"><a class="nav-link text-danger" href="/logout"><i class="fas fa-sign-out-alt"></i> Logout</a></li>
                    </ul>
                </div>
            </div>
        </nav>

        <div class="dashboard-header">
            <div class="container">
                <div class="row align-items-center">
                    <div class="col-md-8">
                        <h2>Welcome back, {current_user.username}! 👋</h2>
                        <p class="text-muted">Here's your wellness overview</p>
                    </div>
                    <div class="col-md-4 text-md-end">
                        {checkin_button}
                    </div>
                </div>
            </div>
        </div>

        <div class="container py-4">
            {stats_html}
            {recent_table}
        </div>

        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    </body>
    </html>
    """)

@router.get("/checkin", response_class=HTMLResponse)
async def checkin_page(request: Request, current_user: User = Depends(get_current_user)):
    return HTMLResponse(content="""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Check-in - MindGuard</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.2/css/all.min.css">
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body { background: #f8fafc; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
            .navbar { background: white !important; box-shadow: 0 2px 20px rgba(0,0,0,0.08); }
            .navbar-brand { font-weight: 700; color: #6C63FF !important; font-size: 1.5rem; }
            .navbar-brand i { margin-right: 10px; }
            .nav-link { color: #4a5568 !important; font-weight: 500; }
            .nav-link:hover { color: #6C63FF !important; }
            .card { border: none; border-radius: 20px; box-shadow: 0 2px 20px rgba(0,0,0,0.06); }
            .card-header { background: white; border-bottom: 1px solid #e2e8f0; border-radius: 20px 20px 0 0 !important; padding: 20px 25px; }
            .form-control { border-radius: 12px; padding: 12px 18px; border: 2px solid #e2e8f0; transition: all 0.3s ease; }
            .form-control:focus { border-color: #6C63FF; box-shadow: 0 0 0 3px rgba(108,99,255,0.1); }
            .btn-primary { background: linear-gradient(135deg, #6C63FF 0%, #5A52D5 100%); border: none; border-radius: 50px; padding: 12px; font-weight: 600; transition: all 0.3s ease; }
            .btn-primary:hover { transform: translateY(-2px); box-shadow: 0 10px 20px rgba(108,99,255,0.3); }
            .form-label { font-weight: 600; color: #2d3748; }
        </style>
    </head>
    <body>
        <nav class="navbar navbar-expand-lg navbar-light">
            <div class="container">
                <a class="navbar-brand" href="/"><i class="fas fa-brain"></i> MindGuard</a>
                <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                    <span class="navbar-toggler-icon"></span>
                </button>
                <div class="collapse navbar-collapse" id="navbarNav">
                    <ul class="navbar-nav ms-auto">
                        <li class="nav-item"><a class="nav-link" href="/dashboard"><i class="fas fa-chart-line"></i> Dashboard</a></li>
                        <li class="nav-item"><a class="nav-link" href="/checkin"><i class="fas fa-clipboard-check"></i> Check-in</a></li>
                        <li class="nav-item"><a class="nav-link" href="/chatbot"><i class="fas fa-robot"></i> AI Chat</a></li>
                        <li class="nav-item"><a class="nav-link" href="/report"><i class="fas fa-file-alt"></i> Report</a></li>
                        <li class="nav-item"><a class="nav-link" href="/settings"><i class="fas fa-cog"></i> Settings</a></li>
                        <li class="nav-item"><a class="nav-link text-danger" href="/logout"><i class="fas fa-sign-out-alt"></i> Logout</a></li>
                    </ul>
                </div>
            </div>
        </nav>

        <div class="container py-4">
            <div class="row justify-content-center">
                <div class="col-lg-8">
                    <div class="card">
                        <div class="card-header">
                            <h4 class="mb-0"><i class="fas fa-clipboard-check text-primary"></i> Daily Wellness Check-in</h4>
                            <small class="text-muted">Take a moment to reflect on your day</small>
                        </div>
                        <div class="card-body p-4">
                            <form action="/checkin" method="post">
                                <div class="mb-3">
                                    <label class="form-label">Mood (1-5)</label>
                                    <input type="number" class="form-control" name="mood" min="1" max="5" value="3" required>
                                    <small class="text-muted">1 = Very bad, 5 = Excellent</small>
                                </div>
                                <div class="row">
                                    <div class="col-md-6 mb-3">
                                        <label class="form-label">Sleep Hours</label>
                                        <input type="number" class="form-control" name="sleep_hours" step="0.5" value="7" required>
                                    </div>
                                    <div class="col-md-6 mb-3">
                                        <label class="form-label">Work/Study Hours</label>
                                        <input type="number" class="form-control" name="work_hours" step="0.5" value="8" required>
                                    </div>
                                </div>
                                <div class="row">
                                    <div class="col-md-6 mb-3">
                                        <label class="form-label">Exercise (minutes)</label>
                                        <input type="number" class="form-control" name="exercise_minutes" value="30" required>
                                    </div>
                                    <div class="col-md-6 mb-3">
                                        <label class="form-label">Water Intake (glasses)</label>
                                        <input type="number" class="form-control" name="water_intake" value="4" required>
                                    </div>
                                </div>
                                <div class="row">
                                    <div class="col-md-6 mb-3">
                                        <label class="form-label">Screen Time (hours)</label>
                                        <input type="number" class="form-control" name="screen_time" step="0.5" value="5" required>
                                    </div>
                                    <div class="col-md-6 mb-3">
                                        <label class="form-label">Stress Level (1-5)</label>
                                        <input type="number" class="form-control" name="stress_level" min="1" max="5" value="3" required>
                                        <small class="text-muted">1 = Low stress, 5 = High stress</small>
                                    </div>
                                </div>
                                <div class="mb-3">
                                    <label class="form-label">Journal Entry <span class="text-muted">(Optional)</span></label>
                                    <textarea class="form-control" name="journal" rows="4" placeholder="How was your day? Share anything you'd like..."></textarea>
                                </div>
                                <button type="submit" class="btn btn-primary w-100"><i class="fas fa-save"></i> Submit Check-in</button>
                            </form>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </body>
    </html>
    """)

@router.post("/checkin")
async def submit_checkin(
    request: Request,
    mood: int = Form(...),
    sleep_hours: float = Form(...),
    work_hours: float = Form(...),
    exercise_minutes: int = Form(...),
    water_intake: int = Form(...),
    screen_time: float = Form(...),
    stress_level: int = Form(...),
    journal: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    checkin_data = {
        'mood': mood,
        'sleep_hours': sleep_hours,
        'work_hours': work_hours,
        'exercise_minutes': exercise_minutes,
        'water_intake': water_intake,
        'screen_time': screen_time,
        'stress_level': stress_level,
        'journal': journal
    }
    burnout_result = wellness_ai.analyze_burnout(checkin_data)
    
    checkin = DailyCheckin(
        user_id=current_user.id,
        mood=mood,
        sleep_hours=sleep_hours,
        work_hours=work_hours,
        exercise_minutes=exercise_minutes,
        water_intake=water_intake,
        screen_time=screen_time,
        stress_level=stress_level,
        journal=journal,
        burnout_score=burnout_result['score']
    )
    db.add(checkin)
    db.commit()
    
    # Get recommendations
    recommendations = wellness_ai.get_recommendations(checkin_data, db, current_user.id)
    
    return HTMLResponse(content=f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Check-in Complete - MindGuard</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.2/css/all.min.css">
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{ background: #f8fafc; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; min-height: 100vh; display: flex; align-items: center; justify-content: center; }}
            .card {{ border: none; border-radius: 20px; box-shadow: 0 20px 60px rgba(0,0,0,0.1); }}
            .btn-primary {{ background: linear-gradient(135deg, #6C63FF 0%, #5A52D5 100%); border: none; border-radius: 50px; padding: 12px 30px; font-weight: 600; transition: all 0.3s ease; }}
            .btn-primary:hover {{ transform: translateY(-2px); box-shadow: 0 10px 20px rgba(108,99,255,0.3); }}
            .btn-outline-primary {{ border: 2px solid #6C63FF; color: #6C63FF; border-radius: 50px; padding: 12px 30px; font-weight: 600; }}
            .btn-outline-primary:hover {{ background: #6C63FF; color: white; }}
            .recommendation-box {{ background: #f7fafc; border-radius: 12px; padding: 20px; margin-top: 20px; text-align: left; }}
            .recommendation-box p {{ margin-bottom: 8px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="row justify-content-center">
                <div class="col-lg-6">
                    <div class="card p-4 text-center">
                        <i class="fas fa-check-circle" style="font-size: 4rem; color: #48bb78;"></i>
                        <h3 class="mt-3">Check-in Complete! 🎉</h3>
                        <div class="row mt-4">
                            <div class="col-6">
                                <div class="p-3 bg-light rounded">
                                    <div class="display-6">{burnout_result['score']}%</div>
                                    <small class="text-muted">Burnout Score</small>
                                </div>
                            </div>
                            <div class="col-6">
                                <div class="p-3 bg-light rounded">
                                    <div class="display-6"><span class="badge bg-{burnout_result['color']} fs-4">{burnout_result['level']}</span></div>
                                    <small class="text-muted">Risk Level</small>
                                </div>
                            </div>
                        </div>
                        <div class="recommendation-box">
                            <h6><i class="fas fa-lightbulb text-warning"></i> AI Recommendations</h6>
                            <div style="white-space: pre-line; font-size: 0.95rem;">{recommendations['recommendations']}</div>
                        </div>
                        <div class="mt-4">
                            <a href="/dashboard" class="btn btn-primary me-2"><i class="fas fa-chart-line"></i> Dashboard</a>
                            <a href="/chatbot" class="btn btn-outline-primary"><i class="fas fa-robot"></i> AI Chat</a>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </body>
    </html>
    """)

@router.get("/chatbot", response_class=HTMLResponse)
async def chatbot_page(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    history = db.query(ChatHistory).filter(
        ChatHistory.user_id == current_user.id
    ).order_by(ChatHistory.timestamp.desc()).limit(10).all()
    
    history_html = ""
    for chat in reversed(history):
        # Convert newlines to <br> for bot responses
        response_html = chat.response.replace('\n', '<br>')
        history_html += f"""
        <div class="message user">
            <div>{chat.message}</div>
            <div class="message-time">{chat.timestamp.strftime('%I:%M %p')}</div>
        </div>
        <div class="message bot">
            <div>{response_html}</div>
            <div class="message-time">{chat.timestamp.strftime('%I:%M %p')}</div>
        </div>
        """
    
    return HTMLResponse(content=f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>AI Chat - MindGuard</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.2/css/all.min.css">
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{ background: #f8fafc; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }}
            .navbar {{ background: white !important; box-shadow: 0 2px 20px rgba(0,0,0,0.08); }}
            .navbar-brand {{ font-weight: 700; color: #6C63FF !important; font-size: 1.5rem; }}
            .navbar-brand i {{ margin-right: 10px; }}
            .nav-link {{ color: #4a5568 !important; font-weight: 500; }}
            .nav-link:hover {{ color: #6C63FF !important; }}
            .card {{ border: none; border-radius: 20px; box-shadow: 0 2px 20px rgba(0,0,0,0.06); }}
            .card-header {{ background: linear-gradient(135deg, #6C63FF 0%, #5A52D5 100%); color: white; border-radius: 20px 20px 0 0 !important; padding: 15px 25px; }}
            .chat-container {{ height: 400px; overflow-y: auto; padding: 20px; background: #f7fafc; border-radius: 0 0 15px 15px; }}
            .message {{ margin-bottom: 15px; padding: 12px 18px; border-radius: 15px; max-width: 80%; }}
            .message.user {{ background: #6C63FF; color: white; margin-left: auto; }}
            .message.bot {{ background: white; color: #2d3748; margin-right: auto; box-shadow: 0 2px 10px rgba(0,0,0,0.05); }}
            .message-time {{ font-size: 0.7rem; opacity: 0.7; margin-top: 5px; }}
            .btn-primary {{ background: linear-gradient(135deg, #6C63FF 0%, #5A52D5 100%); border: none; border-radius: 50px; padding: 12px 30px; font-weight: 600; transition: all 0.3s ease; }}
            .btn-primary:hover {{ transform: translateY(-2px); box-shadow: 0 10px 20px rgba(108,99,255,0.3); }}
            .form-control {{ border-radius: 12px; padding: 12px 18px; border: 2px solid #e2e8f0; }}
            .form-control:focus {{ border-color: #6C63FF; box-shadow: 0 0 0 3px rgba(108,99,255,0.1); }}
        </style>
    </head>
    <body>
        <nav class="navbar navbar-expand-lg navbar-light">
            <div class="container">
                <a class="navbar-brand" href="/"><i class="fas fa-brain"></i> MindGuard</a>
                <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                    <span class="navbar-toggler-icon"></span>
                </button>
                <div class="collapse navbar-collapse" id="navbarNav">
                    <ul class="navbar-nav ms-auto">
                        <li class="nav-item"><a class="nav-link" href="/dashboard"><i class="fas fa-chart-line"></i> Dashboard</a></li>
                        <li class="nav-item"><a class="nav-link" href="/checkin"><i class="fas fa-clipboard-check"></i> Check-in</a></li>
                        <li class="nav-item"><a class="nav-link" href="/chatbot"><i class="fas fa-robot"></i> AI Chat</a></li>
                        <li class="nav-item"><a class="nav-link" href="/report"><i class="fas fa-file-alt"></i> Report</a></li>
                        <li class="nav-item"><a class="nav-link" href="/settings"><i class="fas fa-cog"></i> Settings</a></li>
                        <li class="nav-item"><a class="nav-link text-danger" href="/logout"><i class="fas fa-sign-out-alt"></i> Logout</a></li>
                    </ul>
                </div>
            </div>
        </nav>

        <div class="container py-4">
            <div class="row justify-content-center">
                <div class="col-lg-8">
                    <div class="card">
                        <div class="card-header">
                            <i class="fas fa-robot"></i> AI Wellness Assistant
                            <small class="ms-2" style="opacity:0.8;"><i class="fas fa-brain"></i> Powered by smart recommendations</small>
                        </div>
                        <div class="card-body p-0">
                            <div class="chat-container" id="chat-container">
                                {history_html if history_html else '''
                                <div class="text-center text-muted py-4">
                                    <i class="fas fa-comment" style="font-size: 3rem; color: #cbd5e0;"></i>
                                    <p class="mt-3">Start a conversation with your AI wellness assistant!</p>
                                    <small>Ask about stress management, sleep tips, or anything wellness-related.</small>
                                </div>
                                '''}
                            </div>
                        </div>
                        <div class="card-footer bg-white border-0 p-3">
                            <form id="chat-form" class="d-flex gap-2">
                                <input type="text" class="form-control" id="chat-input" placeholder="Type your message..." required>
                                <button type="submit" class="btn btn-primary"><i class="fas fa-paper-plane"></i> Send</button>
                            </form>
                            <div class="mt-2"><small class="text-muted"><i class="fas fa-info-circle"></i> Your conversations are private.</small></div>
                        </div>
                    </div>

                    <div class="mt-4">
                        <div class="card p-3">
                            <h6 class="mb-2"><i class="fas fa-lightbulb text-warning"></i> Suggested Topics</h6>
                            <div class="d-flex flex-wrap gap-2">
                                <button class="btn btn-sm btn-outline-secondary suggestion-btn" data-message="I've been feeling stressed lately. Can you help?"><i class="fas fa-stress"></i> Stress</button>
                                <button class="btn btn-sm btn-outline-secondary suggestion-btn" data-message="I'm having trouble sleeping. Any advice?"><i class="fas fa-moon"></i> Sleep</button>
                                <button class="btn btn-sm btn-outline-secondary suggestion-btn" data-message="How can I improve my work-life balance?"><i class="fas fa-balance-scale"></i> Balance</button>
                                <button class="btn btn-sm btn-outline-secondary suggestion-btn" data-message="What are some quick ways to reduce anxiety?"><i class="fas fa-heart"></i> Anxiety</button>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <script>
            document.getElementById('chat-form').addEventListener('submit', async function(e) {{
                e.preventDefault();
                var input = document.getElementById('chat-input');
                var message = input.value.trim();
                if (!message) return;
                
                var container = document.getElementById('chat-container');
                var userMsg = document.createElement('div');
                userMsg.className = 'message user';
                userMsg.innerHTML = message + '<div class="message-time">Just now</div>';
                container.appendChild(userMsg);
                input.value = '';
                
                try {{
                    var response = await fetch('/api/chat', {{
                        method: 'POST',
                        headers: {{ 'Content-Type': 'application/json' }},
                        body: JSON.stringify({{ message: message }})
                    }});
                    var data = await response.json();
                    var botMsg = document.createElement('div');
                    botMsg.className = 'message bot';
                    // Convert newlines to <br>
                    var responseText = data.response || 'Sorry, I had trouble processing your request.';
                    botMsg.innerHTML = responseText.replace(/\\n/g, '<br>') + '<div class="message-time">Just now</div>';
                    container.appendChild(botMsg);
                }} catch(error) {{
                    var botMsg = document.createElement('div');
                    botMsg.className = 'message bot';
                    botMsg.innerHTML = 'Network error. Please try again.' + '<div class="message-time">Just now</div>';
                    container.appendChild(botMsg);
                }}
                container.scrollTop = container.scrollHeight;
            }});

            document.querySelectorAll('.suggestion-btn').forEach(function(btn) {{
                btn.addEventListener('click', function() {{
                    document.getElementById('chat-input').value = this.dataset.message;
                    document.getElementById('chat-form').dispatchEvent(new Event('submit'));
                }});
            }});
        </script>
    </body>
    </html>
    """)

@router.post("/api/chat")
async def chat_api(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    data = await request.json()
    message = data.get('message', '')
    
    if not message:
        return JSONResponse({"error": "Message is required"}, status_code=400)
    
    response = wellness_ai.chat(message, current_user.id, db)
    
    chat = ChatHistory(
        user_id=current_user.id,
        message=message,
        response=response
    )
    db.add(chat)
    db.commit()
    
    return JSONResponse({"response": response})

@router.get("/report", response_class=HTMLResponse)
async def report_page(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    charts = create_wellness_charts(current_user.id, db)
    weekly_summary = calculate_weekly_summary(current_user.id, db)
    
    return HTMLResponse(content=f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Report - MindGuard</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.2/css/all.min.css">
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{ background: #f8fafc; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }}
            .navbar {{ background: white !important; box-shadow: 0 2px 20px rgba(0,0,0,0.08); }}
            .navbar-brand {{ font-weight: 700; color: #6C63FF !important; font-size: 1.5rem; }}
            .navbar-brand i {{ margin-right: 10px; }}
            .nav-link {{ color: #4a5568 !important; font-weight: 500; }}
            .nav-link:hover {{ color: #6C63FF !important; }}
            .card {{ border: none; border-radius: 20px; box-shadow: 0 2px 20px rgba(0,0,0,0.06); }}
            .stat-number {{ font-size: 2.5rem; font-weight: 700; color: #6C63FF; }}
            .btn-primary {{ background: linear-gradient(135deg, #6C63FF 0%, #5A52D5 100%); border: none; border-radius: 50px; padding: 12px 30px; font-weight: 600; transition: all 0.3s ease; }}
            .btn-primary:hover {{ transform: translateY(-2px); box-shadow: 0 10px 20px rgba(108,99,255,0.3); }}
        </style>
    </head>
    <body>
        <nav class="navbar navbar-expand-lg navbar-light">
            <div class="container">
                <a class="navbar-brand" href="/"><i class="fas fa-brain"></i> MindGuard</a>
                <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                    <span class="navbar-toggler-icon"></span>
                </button>
                <div class="collapse navbar-collapse" id="navbarNav">
                    <ul class="navbar-nav ms-auto">
                        <li class="nav-item"><a class="nav-link" href="/dashboard"><i class="fas fa-chart-line"></i> Dashboard</a></li>
                        <li class="nav-item"><a class="nav-link" href="/checkin"><i class="fas fa-clipboard-check"></i> Check-in</a></li>
                        <li class="nav-item"><a class="nav-link" href="/chatbot"><i class="fas fa-robot"></i> AI Chat</a></li>
                        <li class="nav-item"><a class="nav-link" href="/report"><i class="fas fa-file-alt"></i> Report</a></li>
                        <li class="nav-item"><a class="nav-link" href="/settings"><i class="fas fa-cog"></i> Settings</a></li>
                        <li class="nav-item"><a class="nav-link text-danger" href="/logout"><i class="fas fa-sign-out-alt"></i> Logout</a></li>
                    </ul>
                </div>
            </div>
        </nav>

        <div class="container py-4">
            <div class="d-flex justify-content-between align-items-center mb-4">
                <h2><i class="fas fa-file-alt text-primary"></i> Wellness Report</h2>
                <button onclick="window.print()" class="btn btn-outline-primary"><i class="fas fa-print"></i> Print / PDF</button>
            </div>

            {f'''
            <div class="row g-4 mb-4">
                <div class="col-md-3 col-6">
                    <div class="card p-3 text-center">
                        <div class="stat-number">{weekly_summary['days_checked']}</div>
                        <div class="text-muted">Days Tracked</div>
                    </div>
                </div>
                <div class="col-md-3 col-6">
                    <div class="card p-3 text-center">
                        <div class="stat-number">{weekly_summary['avg_mood']}</div>
                        <div class="text-muted">Avg Mood</div>
                    </div>
                </div>
                <div class="col-md-3 col-6">
                    <div class="card p-3 text-center">
                        <div class="stat-number">{weekly_summary['avg_sleep']}h</div>
                        <div class="text-muted">Avg Sleep</div>
                    </div>
                </div>
                <div class="col-md-3 col-6">
                    <div class="card p-3 text-center">
                        <div class="stat-number">{weekly_summary['avg_burnout']}%</div>
                        <div class="text-muted">Burnout Risk</div>
                    </div>
                </div>
            </div>
            ''' if weekly_summary else '''
            <div class="text-center py-5">
                <i class="fas fa-file-alt" style="font-size: 4rem; color: #cbd5e0;"></i>
                <h4 class="mt-3">No data available yet</h4>
                <p class="text-muted">Complete daily check-ins to generate your wellness report.</p>
                <a href="/checkin" class="btn btn-primary"><i class="fas fa-clipboard-check"></i> Start Check-in</a>
            </div>
            '''}

            {f'''
            <div class="row mt-4">
                <div class="col-12">
                    <div class="card p-4">
                        <h5><i class="fas fa-chart-line text-primary"></i> Wellness Charts</h5>
                        <div class="row">
                            <div class="col-12 mb-4">
                                <h6>Mood Trend</h6>
                                <img src="data:image/png;base64,{charts['mood']}" alt="Mood Chart" class="img-fluid rounded">
                            </div>
                            <div class="col-12 mb-4">
                                <h6>Burnout Risk Trend</h6>
                                <img src="data:image/png;base64,{charts['burnout']}" alt="Burnout Chart" class="img-fluid rounded">
                            </div>
                            <div class="col-12">
                                <h6>Sleep vs Stress</h6>
                                <img src="data:image/png;base64,{charts['sleep_stress']}" alt="Sleep Stress Chart" class="img-fluid rounded">
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            ''' if charts else ''}
        </div>
    </body>
    </html>
    """)

@router.get("/settings", response_class=HTMLResponse)
async def settings_page(
    request: Request,
    current_user: User = Depends(get_current_user)
):
    return HTMLResponse(content=f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Settings - MindGuard</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.2/css/all.min.css">
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{ background: #f8fafc; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }}
            .navbar {{ background: white !important; box-shadow: 0 2px 20px rgba(0,0,0,0.08); }}
            .navbar-brand {{ font-weight: 700; color: #6C63FF !important; font-size: 1.5rem; }}
            .navbar-brand i {{ margin-right: 10px; }}
            .nav-link {{ color: #4a5568 !important; font-weight: 500; }}
            .nav-link:hover {{ color: #6C63FF !important; }}
            .card {{ border: none; border-radius: 20px; box-shadow: 0 2px 20px rgba(0,0,0,0.06); }}
            .card-header {{ background: white; border-bottom: 1px solid #e2e8f0; border-radius: 20px 20px 0 0 !important; padding: 20px 25px; }}
            .danger-zone {{ border: 2px solid #fed7d7; border-radius: 16px; padding: 25px; background: #fff5f5; }}
            .btn-danger {{ background: #e53e3e; border: none; border-radius: 50px; padding: 12px 30px; font-weight: 600; }}
            .btn-danger:hover {{ background: #c53030; }}
        </style>
    </head>
    <body>
        <nav class="navbar navbar-expand-lg navbar-light">
            <div class="container">
                <a class="navbar-brand" href="/"><i class="fas fa-brain"></i> MindGuard</a>
                <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                    <span class="navbar-toggler-icon"></span>
                </button>
                <div class="collapse navbar-collapse" id="navbarNav">
                    <ul class="navbar-nav ms-auto">
                        <li class="nav-item"><a class="nav-link" href="/dashboard"><i class="fas fa-chart-line"></i> Dashboard</a></li>
                        <li class="nav-item"><a class="nav-link" href="/checkin"><i class="fas fa-clipboard-check"></i> Check-in</a></li>
                        <li class="nav-item"><a class="nav-link" href="/chatbot"><i class="fas fa-robot"></i> AI Chat</a></li>
                        <li class="nav-item"><a class="nav-link" href="/report"><i class="fas fa-file-alt"></i> Report</a></li>
                        <li class="nav-item"><a class="nav-link" href="/settings"><i class="fas fa-cog"></i> Settings</a></li>
                        <li class="nav-item"><a class="nav-link text-danger" href="/logout"><i class="fas fa-sign-out-alt"></i> Logout</a></li>
                    </ul>
                </div>
            </div>
        </nav>

        <div class="container py-4">
            <div class="row justify-content-center">
                <div class="col-lg-7">
                    <div class="card mb-4">
                        <div class="card-header">
                            <h4 class="mb-0"><i class="fas fa-user text-primary"></i> Account Info</h4>
                        </div>
                        <div class="card-body p-4">
                            <p><strong>Username:</strong> {current_user.username}</p>
                            <p><strong>Email:</strong> {current_user.email}</p>
                            <p class="mb-0"><strong>Full Name:</strong> {current_user.full_name or "—"}</p>
                        </div>
                    </div>

                    <div class="danger-zone">
                        <h5 class="text-danger"><i class="fas fa-exclamation-triangle"></i> Danger Zone</h5>
                        <p class="text-muted">Deleting your account permanently removes your profile, all daily check-ins, and your AI chat history. This action cannot be undone.</p>
                        <form action="/settings/delete-account" method="post" onsubmit="return confirm('Are you sure you want to permanently delete your account? This cannot be undone.');">
                            <button type="submit" class="btn btn-danger"><i class="fas fa-trash-alt"></i> Delete My Account</button>
                        </form>
                    </div>
                </div>
            </div>
        </div>
    </body>
    </html>
    """)

@router.post("/settings/delete-account")
async def delete_account(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Remove dependent records first (no cascade configured on the models)
    db.query(ChatHistory).filter(ChatHistory.user_id == current_user.id).delete()
    db.query(DailyCheckin).filter(DailyCheckin.user_id == current_user.id).delete()
    db.query(User).filter(User.id == current_user.id).delete()
    db.commit()

    response = RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
    response.delete_cookie("access_token")
    return response

@router.get("/logout")
async def logout():
    response = RedirectResponse(url="/")
    response.delete_cookie("access_token")
    return response