from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone
import sys

app = Flask(__name__)
app.secret_key = 'top-secret'

# Database Setup
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///songlists.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Database Model
class Recommendation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120))  # added to match your form
    genre = db.Column(db.String(100), nullable=False)
    artist = db.Column(db.Text, nullable=False)
    song = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))

with app.app_context():
    db.create_all()

# My Page Navigations

@app.route('/')
def index():
    return redirect(url_for('Home'))

@app.route('/Home')
def Home():
    return render_template('Home.html')

@app.route('/Music')
def Music():
    return render_template('Music.html')

@app.route('/About')
def About():
    return render_template('About.html')

# Recommendation Form
@app.route('/Recommendations', methods=['GET','POST'])
def Recommendations():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        genre = request.form.get('genre', '').strip()
        artist = request.form.get('artist', '').strip()
        song = request.form.get('song', '').strip()

        # Validation
        if not name or not email or not genre or not artist or not song:
            error = "Please fill in all required fields"
            return render_template('Recommendations.html', error=error)
        
        try:
            new_recommendation = Recommendation(
                name=name,
                email=email,
                genre=genre,
                artist=artist,
                song=song
            )
            db.session.add(new_recommendation)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            error = "An error occurred while saving your song recommendation."
            return render_template('Recommendations.html', error=error)

        return render_template(
            'RecommendationSuccess.html',
            name=name,
            email=email,
            genre=genre,
            artist=artist,
            song=song
        )

    return render_template('Recommendations.html')


# Anything Admin

# Admin - View all recommendations
@app.route('/admin/recommendations')
def Admin_recommendations():
    recommendations = Recommendation.query.all()
    return render_template('Admin_recommendations.html', recommendations=recommendations)

# Admin - Delete recommendation
@app.route('/admin/recommendations/delete/<int:id>', methods=['POST'])
def delete_recommendation(id):
    recommendation = Recommendation.query.get_or_404(id)
    try:
        db.session.delete(recommendation)
        db.session.commit()
        return redirect(url_for('Admin_recommendations'))
    except:
        db.session.rollback()
        return "Error deleting recommendation", 500

# Admin - Edit recommendation
@app.route('/admin/recommendations/edit/<int:id>', methods=['GET','POST'])
def edit_recommendation(id):
    recommendation = Recommendation.query.get_or_404(id)

    if request.method == 'POST':
        recommendation.name = request.form['name']
        recommendation.genre = request.form['genre']
        recommendation.artist = request.form['artist']
        recommendation.song = request.form['song']

        try:
            db.session.commit()
            return redirect(url_for('Admin_recommendations'))
        except:
            db.session.rollback()
            error = "An error occurred while updating the recommendation."
            return render_template('edit_recommendation.html', recommendation=recommendation, error=error)

    return render_template('edit_recommendation.html', recommendation=recommendation)



if __name__ == '__main__':
    app.run(debug=True)

