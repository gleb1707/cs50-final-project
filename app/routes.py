from flask import Blueprint, render_template, url_for, flash, redirect, request, abort
from flask_login import login_user, current_user, logout_user, login_required
from app import db
from app.models import User, Post
from app.forms import RegistrationForm, LoginForm, PostForm
import requests
from datetime import datetime, timedelta
import wikipedia
from googleapiclient.discovery import build

main = Blueprint('main', __name__)

# Fallback mock data
art_instructions = {
    'portrait': 'To draw a portrait, start with basic shapes for the head, then add features like eyes, nose, and mouth.',
    'landscape': 'For landscapes, sketch the horizon line, then add trees, mountains, and sky.',
    'still life': 'Still life involves drawing objects like fruits or vases, focus on shapes and shadows.'
}

mock_articles = [
    {'title': 'How to Draw Portraits', 'url': 'https://example.com/portrait', 'age': 1, 'length': '5 min'},
    {'title': 'Landscape Drawing Tips', 'url': 'https://example.com/landscape', 'age': 2, 'length': '10 min'},
]

mock_videos = [
    {'title': 'Portrait Tutorial', 'url': 'https://youtube.com/watch?v=example1', 'age': 1, 'length': '15 min'},
    {'title': 'Landscape Video', 'url': 'https://youtube.com/watch?v=example2', 'age': 2, 'length': '20 min'},
]

@main.route('/')
def home():
    return render_template('home.html')

@main.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data, date_of_birth=form.date_of_birth.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Your account has been created!', 'success')
        return redirect(url_for('main.login'))
    return render_template('register.html', title='Register', form=form)

@main.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=True)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('main.home'))
        else:
            flash('Login unsuccessful. Please check email and password', 'danger')
    return render_template('login.html', title='Login', form=form)

@main.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('main.home'))

@main.route('/search', methods=['GET', 'POST'])
@login_required
def search():
    if request.method == 'POST':
        topic = request.form.get('topic')
        age_filter = request.form.get('age', type=int)
        length_filter = request.form.get('length')
        
        # Get instructions from Wikipedia
        try:
            instruction = wikipedia.summary(topic + ' drawing', sentences=3)
        except:
            instruction = art_instructions.get(topic.lower(), 'No instructions available for this topic.')
        
        # Get articles from Wikipedia search
        try:
            pages = wikipedia.search(topic + ' drawing', results=5)
            articles = [{'title': page, 'url': f"https://en.wikipedia.org/wiki/{page.replace(' ', '_')}", 'age': 1, 'length': '5 min'} for page in pages[:5]]
        except:
            articles = mock_articles
        
        # Get videos from YouTube
        try:
            from flask import current_app
            youtube = build('youtube', 'v3', developerKey=current_app.config['YOUTUBE_API_KEY'])
            request_yt = youtube.search().list(part='snippet', q=topic + ' drawing tutorial', type='video', maxResults=5, order='relevance')
            response = request_yt.execute()
            videos = []
            for item in response['items']:
                video_id = item['id']['videoId']
                videos.append({'title': item['snippet']['title'], 'url': f"https://www.youtube.com/watch?v={video_id}", 'age': 1, 'length': '10 min'})
        except:
            videos = mock_videos
        
        # Apply filters
        if age_filter:
            articles = [a for a in articles if a['age'] <= age_filter]
            videos = [v for v in videos if v['age'] <= age_filter]
        if length_filter:
            articles = [a for a in articles if length_filter in a['length']]
            videos = [v for v in videos if length_filter in v['length']]
        
        return render_template('results.html', topic=topic, instruction=instruction, articles=articles, videos=videos)
    return render_template('search.html')

@main.route('/discussion')
@login_required
def discussion():
    posts = Post.query.all()
    return render_template('discussion.html', posts=posts)

@main.route('/discussion/new', methods=['GET', 'POST'])
@login_required
def new_post():
    form = PostForm()
    if form.validate_on_submit():
        post = Post(title=form.title.data, content=form.content.data, author=current_user)
        db.session.add(post)
        db.session.commit()
        flash('Your post has been created!', 'success')
        return redirect(url_for('main.discussion'))
    return render_template('create_post.html', title='New Post', form=form)