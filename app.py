from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy

api = Flask(__name__)
api.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///students.db"
api.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(api)

class Pupil(db.Model):
    identifier = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    years_old = db.Column(db.Integer, nullable=False)

    def serialize(self):
        return {
            "id": self.identifier,
            "name": self.full_name,
            "age": self.years_old
        }

with api.app_context():
    db.create_all()

@api.route("/")
def root():
    return "Hello from another version!"

@api.route("/students", methods=["GET"])
def list_pupils():
    pupils = Pupil.query.all()
    return jsonify([p.serialize() for p in pupils])

@api.route("/students", methods=["POST"])
def create_pupil():
    payload = request.get_json()
    if not payload or "name" not in payload or "age" not in payload:
        return jsonify({"error": "Les champs 'name' et 'age' sont obligatoires."}), 400

    new_pupil = Pupil(full_name=payload["name"], years_old=payload["age"])
    db.session.add(new_pupil)
    db.session.commit()
    return jsonify(new_pupil.serialize()), 201

@api.route("/students/<int:student_id>", methods=["GET"])
def fetch_pupil(student_id):
    pupil = Pupil.query.get(student_id)
    if pupil is None:
        return jsonify({"error": "Pupil not found"}), 404
    return jsonify(pupil.serialize())

@api.route("/students/<int:student_id>", methods=["PUT"])
def edit_pupil(student_id):
    pupil = Pupil.query.get(student_id)
    if pupil is None:
        return jsonify({"error": "Pupil not found"}), 404

    payload = request.get_json() or {}
    if "name" in payload:
        pupil.full_name = payload["name"]
    if "age" in payload:
        pupil.years_old = payload["age"]

    db.session.commit()
    return jsonify(pupil.serialize()), 200

@api.route("/students/<int:student_id>", methods=["DELETE"])
def remove_pupil(student_id):
    pupil = Pupil.query.get(student_id)
    if pupil is None:
        return jsonify({"success": False, "error": "Pupil not found"}), 404

    db.session.delete(pupil)
    db.session.commit()
    return jsonify({"success": True}), 200

if __name__ == "__main__":
    api.run(debug=True)
