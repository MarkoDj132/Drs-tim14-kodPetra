from datetime import datetime

from app.extensions import db


class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    birth_date = db.Column(db.Date, nullable=False)
    gender = db.Column(db.String(20), nullable=False)
    country = db.Column(db.String(60), nullable=False)
    street = db.Column(db.String(100), nullable=False)
    number = db.Column(db.String(20), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="planinar")  # planinar | autor | admin
    image = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id, "first_name": self.first_name, "last_name": self.last_name,
            "email": self.email, "birth_date": self.birth_date.isoformat(),
            "gender": self.gender, "country": self.country, "street": self.street,
            "number": self.number, "role": self.role,
            "image": "/uploads/" + self.image if self.image else None,
            "created_at": self.created_at.isoformat(),
        }


class RoleRequest(db.Model):
    __tablename__ = "role_requests"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="pending")  # pending | approved | rejected
    reason = db.Column(db.Text)  # razlog odbijanja
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    decided_at = db.Column(db.DateTime)
    user = db.relationship("User")


class Trail(db.Model):
    __tablename__ = "trails"
    id = db.Column(db.Integer, primary_key=True)
    author_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name = db.Column(db.String(150), nullable=False)
    massif = db.Column(db.String(80), nullable=False)
    trail_type = db.Column(db.String(40), nullable=False)
    length_km = db.Column(db.Float, nullable=False)
    elevation_gain = db.Column(db.Integer, nullable=False)
    max_altitude = db.Column(db.Integer, nullable=False)
    peak_lat = db.Column(db.Float, nullable=False)
    peak_lon = db.Column(db.Float, nullable=False)
    season = db.Column(db.String(60))
    start_time = db.Column(db.String(40))
    duration = db.Column(db.String(40))
    difficulty = db.Column(db.String(20), nullable=False)  # laka | srednja | zahtevna
    group_size = db.Column(db.String(40))
    equipment = db.Column(db.Text)
    steps = db.Column(db.Text)  # opis rute po deonicama
    image = db.Column(db.String(255))
    is_marked = db.Column(db.Boolean, default=False)
    has_water = db.Column(db.Boolean, default=False)
    has_hut = db.Column(db.Boolean, default=False)
    kid_friendly = db.Column(db.Boolean, default=False)
    pets_allowed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    author = db.relationship("User")


class Completion(db.Model):  # dnevnik prelazaka
    __tablename__ = "completions"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    trail_id = db.Column(db.Integer, db.ForeignKey("trails.id", ondelete="CASCADE"), nullable=False)
    date = db.Column(db.Date, nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)
    distance_km = db.Column(db.Float, nullable=False)
    weather = db.Column(db.String(20), nullable=False)
    image = db.Column(db.String(255))


class Rating(db.Model):
    __tablename__ = "ratings"
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    trail_id = db.Column(db.Integer, db.ForeignKey("trails.id", ondelete="CASCADE"), primary_key=True)
    value = db.Column(db.Integer, nullable=False)  # 1-5


class Comment(db.Model):
    __tablename__ = "comments"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    trail_id = db.Column(db.Integer, db.ForeignKey("trails.id", ondelete="CASCADE"), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    text = db.Column(db.Text, nullable=False)
    image = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Favorite(db.Model):
    __tablename__ = "favorites"
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    trail_id = db.Column(db.Integer, db.ForeignKey("trails.id", ondelete="CASCADE"), primary_key=True)


class Follow(db.Model):
    __tablename__ = "follows"
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    trail_id = db.Column(db.Integer, db.ForeignKey("trails.id", ondelete="CASCADE"), primary_key=True)


class Notification(db.Model):
    __tablename__ = "notifications"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    trail_id = db.Column(db.Integer, db.ForeignKey("trails.id", ondelete="CASCADE"))
    message = db.Column(db.String(255), nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
