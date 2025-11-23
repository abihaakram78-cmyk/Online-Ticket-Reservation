from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.secret_key = "supersecretkey"

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tickets.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# -------------------- MODELS --------------------
class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    date = db.Column(db.String(50), nullable=False)
    venue = db.Column(db.String(100))
    price = db.Column(db.Float, default=0.0)
    capacity = db.Column(db.Integer, default=100)
    image = db.Column(db.String(200))
    featured = db.Column(db.Boolean, default=False)
    tags = db.Column(db.String(200))
    bookings = db.Column(db.Integer, default=0)
    booked_by = db.Column(db.Text, default="")

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('event.id'), nullable=False)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100))
    tickets = db.Column(db.Integer)
    payment_method = db.Column(db.String(50))
    seat_numbers = db.Column(db.String(200))
    status = db.Column(db.String(20), default='pending')
    booked_on = db.Column(db.DateTime, default=datetime.now)
    
    event = db.relationship('Event', backref=db.backref('booking_list', lazy=True))

# -------------------- DATABASE INITIALIZATION --------------------
with app.app_context():
    db.create_all()
    if Event.query.count() == 0:
        events_data = [
            ("Rock Concert", "Best rock concert in town🎸", "2025-12-20 19:00", "City Hall", 50.0, 200, "rock_concert.jpg", True, "Music,Live"),
            ("Tech Seminar", "Learn latest tech trends💻", "2025-12-25 10:00", "Tech Park", 0.0, 150, "tech_seminar.jpg", True, "Tech,Learning,Free"),
            ("Welcome Party", "Memorable Welcome for Everyone🎉", "2025-02-21 19:00", "City Hall", 100.0, 300, "welcome_party.jpg", True, "Music,Live"),
            ("Sports Festival", "Celebration of sports and teamwork🏅", "2025-12-21 16:00", "Gaddafi Stadium Lahore", 150.0, 500, "sports_festival.jpg", True, "Sports"),
            ("Annual Culture Night", "Celebration of art and culture", "2025-11-26 16:00", "Alhamra Arts Council,Lahore", 100.0, 300, "culture_festival.jpg", True, "Culture,Music,Dance,Fun"),
            ("Food Carnival", "Taste delicious foods from all around🍔", "2025-12-10 12:00", "Food Park", 20.0, 400, "food_carnival.jpg", False, "Food,Fun"),
            ("Book Fair", "Explore latest books and authors📚", "2025-12-15 10:00", "Expo Center", 5.0, 300, "book_fair.jpg", False, "Books,Learning"),
            ("Charity Run", "Run for a cause and help the community🏃‍♂️", "2025-11-30 06:00", "City Park", 0.0, 1000, "charity_run.jpg", True, "Sports,Charity,Health"),
            ("Comedy Night", "Laugh out loud with top comedians😂", "2025-12-05 20:00", "Comedy Club", 50.0, 150, "comedy_night.jpg", False, "Comedy,Live"),
            ("Fashion Show", "Latest fashion trends on runway👗", "2025-12-18 18:00", "Grand Hotel", 80.0, 200, "fashion_show.jpg", True, "Fashion,Show"),
            ("Movie Premiere", "Premiere of the blockbuster movie🎬", "2025-12-22 19:00", "Cinema Hall", 15.0, 250, "movie_premiere.jpg", True, "Movies,Premiere"),
            ("Music Festival", "3 days of music, fun and food🎵", "2025-12-28 14:00", "Open Grounds", 100.0, 800, "music_festival.jpg", True, "Music,Live,Fun"),
            ("Science Expo", "Discover latest innovations🔬", "2025-12-12 09:00", "Science Center", 0.0, 500, "science_expo.jpg", False, "Science,Tech,Learning"),
            ("Theatre Play", "A mesmerizing drama performance🎭", "2025-12-08 18:30", "City Theatre", 60.0, 180, "theatre_play.jpg", True, "Drama,Live,Theatre"),
            ("Yoga Workshop", "Relax, meditate and learn Yoga🧘‍♀️", "2025-11-29 07:00", "Yoga Center", 25.0, 100, "yoga_workshop.jpg", False, "Health,Fitness,Yoga")
        ]

        for data in events_data:
            event = Event(
                title=data[0], description=data[1], date=data[2], venue=data[3],
                price=data[4], capacity=data[5], image=data[6], featured=data[7], tags=data[8]
            )
            db.session.add(event)
        db.session.commit()

# -------------------- HOME ROUTE --------------------
@app.route('/')
def home():
    events = Event.query.all()
    total_events = len(events)
    total_booked = sum(event.bookings for event in events)

    for event in events:
        try:
            event.formatted_date = datetime.strptime(event.date, "%Y-%m-%d %H:%M").strftime("%d %b %Y, %I:%M %p")
        except ValueError:
            event.formatted_date = event.date
        event.sold_out = event.capacity - event.bookings <= 0

    return render_template("home.html", events=events, total_events=total_events, total_booked=total_booked)

# -------------------- BOOKING ROUTE --------------------
@app.route('/book/<int:event_id>', methods=["GET", "POST"])
def book_ticket(event_id):
    event = Event.query.get_or_404(event_id)
    available = event.capacity - event.bookings

    if request.method == "POST":
        name = request.form['name']
        email = request.form['email']
        tickets = int(request.form['tickets'])
        payment_method = request.form['payment']

        if tickets <= 0 or tickets > available:
            message = f"Invalid number of tickets! Only {available} available."
            color = "error"
            return render_template("message.html", message=message, color=color)

        seat_numbers = f"{event.bookings + 1} - {event.bookings + tickets}"

        new_booking = Booking(
            event_id=event.id, name=name, email=email,
            tickets=tickets, payment_method=payment_method,
            seat_numbers=seat_numbers, status='pending'
        )
        db.session.add(new_booking)
        db.session.commit()

        message = f"{name}, your booking request for '{event.title}' has been submitted and is pending approval."
        color = "success"
        return render_template("message.html", message=message, color=color)

    return render_template("book.html", event=event, available=available)

# -------------------- SEARCH ROUTE --------------------
@app.route('/search')
def search_events():
    query = request.args.get('q', '').strip()
    results = Event.query.filter(
        Event.title.ilike(f"%{query}%") |
        Event.tags.ilike(f"%{query}%") |
        Event.venue.ilike(f"%{query}%")
    ).all()

    for event in results:
        try:
            event.formatted_date = datetime.strptime(event.date, "%Y-%m-%d %H:%M").strftime("%d %b %Y, %I:%M %p")
        except ValueError:
            event.formatted_date = event.date

    return render_template("event_search.html", results=results, query=query)

# -------------------- ADMIN LOGIN --------------------
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin*111"

@app.route('/admin_login', methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form['username']
        password = request.form['password']

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            return redirect(url_for('admin_dashboard'))
        else:
            flash("Invalid username or password!", "error")
            return redirect(url_for('admin_login'))

    return render_template("admin_login.html")

# -------------------- ADMIN DASHBOARD --------------------
@app.route('/admin_dashboard')
def admin_dashboard():
    events = Event.query.all()
    total_events = len(events)
    total_booked = sum(event.bookings for event in events)
    return render_template("admin_dashboard.html", events=events, total_events=total_events, total_booked=total_booked)

# -------------------- RUN --------------------
if __name__ == "__main__":
    app.run(debug=True)
