from flask import Flask, render_template, request, redirect, session, send_file
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config
from models import db, User, Resume, VideoResume, AudioResume, Review
from utils.pdf_generator import generate_pdf
from utils.ats import ats_suggestions
from utils.ats_score import calculate_ats

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

with app.app_context():
    db.create_all()


# HOME
@app.route("/")
def home():

    total_resumes = Resume.query.count()

    testimonials = Review.query.all()

    avg_rating = db.session.query(db.func.avg(Review.rating)).scalar() or 0
    avg_rating = round(avg_rating,1)

    avg_score = db.session.query(db.func.avg(Resume.ats_score)).scalar() or 0
    avg_score = round(avg_score)

    top_resume = Resume.query.order_by(Resume.ats_score.desc()).first()
    top_score = top_resume.ats_score if top_resume else 0

    leaderboard_rank = 1

    return render_template(
        "home.html",
        testimonials=testimonials,
        total_resumes=total_resumes,
        avg_score=avg_score,
        top_score=top_score,
        leaderboard_rank=leaderboard_rank,
        avg_rating=avg_rating
    )
# REGISTER
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])

        user = User(username=username, email=email, password=password)

        db.session.add(user)
        db.session.commit()

        return redirect("/login")

    return render_template("register.html")


# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):

            session["user_id"] = user.id
            session["is_admin"] = user.is_admin

            return redirect("/dashboard")

        else:
            return "Invalid Email or Password"

    return render_template("login.html")


# LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# DASHBOARD
@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect("/login")

    resumes = Resume.query.filter_by(user_id=session["user_id"]).all()

    return render_template("dashboard.html", resumes=resumes)


# PROFILE
@app.route("/profile/<int:id>")
def profile(id):

    if "user_id" not in session:
        return redirect("/login")

    user = User.query.get_or_404(id)

    resumes = Resume.query.filter_by(user_id=id).all()

    return render_template("profile.html", user=user, resumes=resumes)


# PORTFOLIO
@app.route("/portfolio/<int:id>")
def portfolio(id):

    user = User.query.get_or_404(id)

    resumes = Resume.query.filter_by(user_id=id).all()

    return render_template("portfolio.html", user=user, resumes=resumes)


# CREATE ADMIN
@app.route("/create_admin")
def create_admin():

    admin = User(
        email="admin@gmail.com",
        password=generate_password_hash("admin123"),
        is_admin=True
    )

    db.session.add(admin)
    db.session.commit()

    return "Admin Created"


# CREATE RESUME
@app.route("/create_resume", methods=["GET", "POST"])
def create_resume():

    if "user_id" not in session:
        return redirect("/login")

    if request.method == "POST":

        full_name = request.form["full_name"]
        skills = request.form["skills"]
        experience = request.form["experience"]
        education = request.form["education"]
        template = request.form["template"]

        text = skills + experience + education

        score = calculate_ats(text)

        tips = ats_suggestions(text)

        resume = Resume(
            full_name=full_name,
            skills=skills,
            experience=experience,
            education=education,
            ats_score=score,
            template=template,
            user_id=session["user_id"]
        )

        db.session.add(resume)
        db.session.commit()

        return redirect("/dashboard")

    return render_template("resume_form.html")


# PREVIEW
@app.route("/preview/<int:id>")
def preview(id):

    resume = Resume.query.get_or_404(id)

    template = f"resume_{resume.template}.html"

    return render_template(template, resume=resume)


# EDIT RESUME
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_resume(id):

    resume = Resume.query.get_or_404(id)

    if resume.user_id != session.get("user_id"):
        return redirect("/dashboard")

    if request.method == "POST":

        resume.full_name = request.form["full_name"]
        resume.skills = request.form["skills"]
        resume.experience = request.form["experience"]
        resume.education = request.form["education"]

        text = resume.skills + resume.experience + resume.education
        resume.ats_score = calculate_ats(text)

        db.session.commit()

        return redirect("/dashboard")

    return render_template("edit_resume.html", resume=resume)


# DELETE RESUME
@app.route("/delete/<int:id>")
def delete_resume(id):

    resume = Resume.query.get_or_404(id)

    if resume.user_id != session.get("user_id"):
        return redirect("/dashboard")

    db.session.delete(resume)
    db.session.commit()

    return redirect("/dashboard")


# DOWNLOAD PDF
@app.route("/download/<int:id>")
def download(id):

    resume = Resume.query.get_or_404(id)

    if resume.user_id != session.get("user_id"):
        return redirect("/dashboard")

    path = generate_pdf(resume)

    return send_file(path, as_attachment=True)


# LEADERBOARD
@app.route("/leaderboard")
def leaderboard():

    resumes = Resume.query.order_by(Resume.ats_score.desc()).limit(10).all()

    return render_template("leaderboard.html", resumes=resumes)


# PUBLIC RESUME
@app.route("/public/<int:id>")
def public_resume(id):

    resume = Resume.query.get_or_404(id)

    return render_template("resume_preview.html", resume=resume)


# ADMIN PANEL
@app.route("/admin")
def admin_dashboard():

    if "user_id" not in session:
        return redirect("/login")

    if not session.get("is_admin"):
        return "Access Denied"

    total_users = User.query.count()
    total_resumes = Resume.query.count()

    users = User.query.all()

    top_resumes = Resume.query.order_by(Resume.ats_score.desc()).limit(5).all()

    return render_template(
        "admin_dashboard.html",
        users=users,
        total_users=total_users,
        total_resumes=total_resumes,
        top_resumes=top_resumes
    )

# AI Containt 
@app.route("/ai_generate", methods=["POST"])
def ai_generate():

    skill = request.form["skill"]

    text = f"""
    Professional {skill} developer with strong problem solving ability.
    Experienced in teamwork, software development and modern technologies.
    Passionate about building scalable applications.
    """

    return {"result": text}
# UPLOAD VIDEO
@app.route("/upload_video", methods=["POST"])
def upload_video():

    file = request.files["video"]

    filename = file.filename
    path = "static/videos/" + filename

    file.save(path)

    video = VideoResume(video=filename, user_id=session["user_id"])

    db.session.add(video)
    db.session.commit()

    return redirect("/dashboard")


# UPLOAD AUDIO
@app.route("/upload_audio", methods=["POST"])
def upload_audio():

    file = request.files["audio"]

    filename = file.filename
    path = "static/audio/" + filename

    file.save(path)

    audio = AudioResume(audio=filename, user_id=session["user_id"])

    db.session.add(audio)
    db.session.commit()

    return redirect("/dashboard")
#
@app.route("/add_review", methods=["POST"])
def add_review():

    name = request.form["name"]
    message = request.form["message"]
    rating = int(request.form["rating"])

    review = Review(
        name=name,
        message=message,
        rating=rating
    )

    db.session.add(review)
    db.session.commit()

    return redirect("/")


@app.route("/delete_review/<int:id>")
def delete_review(id):

    review = Review.query.get(id)

    db.session.delete(review)
    db.session.commit()

    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)