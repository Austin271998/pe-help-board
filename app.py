
import os
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
db_url = os.environ.get('DATABASE_URL', 'sqlite:///helpboard.db')
if db_url.startswith('postgres://'):
    db_url = db_url.replace('postgres://', 'postgresql://', 1)
app.config['SQLALCHEMY_DATABASE_URI'] = db_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(20), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    contact = db.Column(db.String(100), nullable=False)
    resolved = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

@app.route('/')
def index():
    filter_type = request.args.get('filter', 'All')
    if filter_type in ['Need Help', 'Can Help']:
        posts = Post.query.filter_by(type=filter_type).order_by(Post.created_at.desc()).all()
    else:
        posts = Post.query.order_by(Post.created_at.desc()).all()
    return render_template('index.html', posts=posts, filter_type=filter_type)

@app.route('/post', methods=['POST'])
def create_post():
    title = request.form.get('title','').strip()
    post_type = request.form.get('type','Need Help')
    category = request.form.get('category','Other')
    location = request.form.get('location','').strip()
    description = request.form.get('description','').strip()
    contact = request.form.get('contact','').strip()
    if title and location and description and contact:
        post = Post(type=post_type, title=title, category=category, location=location, description=description, contact=contact)
        db.session.add(post)
        db.session.commit()
    return redirect(url_for('index'))

@app.route('/resolve/<int:post_id>', methods=['POST'])
def resolve(post_id):
    post = Post.query.get_or_404(post_id)
    post.resolved = not post.resolved
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/delete/<int:post_id>', methods=['POST'])
def delete(post_id):
    post = Post.query.get_or_404(post_id)
    db.session.delete(post)
    db.session.commit()
    return redirect(url_for('index'))

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)
