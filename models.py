from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100))
    email = db.Column(db.String(120), unique=True)
    password = db.Column(db.String(200))
    is_admin = db.Column(db.Boolean, default=False)


class Resume(db.Model):

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(200))
    skills = db.Column(db.Text)
    experience = db.Column(db.Text)
    education = db.Column(db.Text)
    ats_score = db.Column(db.Integer)
    template = db.Column(db.String(50))
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))


class VideoResume(db.Model):

    id = db.Column(db.Integer, primary_key=True)
    video = db.Column(db.String(200))
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))


class AudioResume(db.Model):

    id = db.Column(db.Integer, primary_key=True)
    audio = db.Column(db.String(200))
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))

class Review(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100))

    message = db.Column(db.Text)

    rating = db.Column(db.Integer, default=5)
