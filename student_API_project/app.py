
from flask import Flask, jsonify, request, render_template
import sqlite3

app = Flask(__name__)

DATABASE = "students.db"


# DATABASE CONNECTION
def get_db_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


# CREATE TABLE
def create_table():
    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            course TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


# HOME PAGE
@app.route("/")
def home():
    return render_template("index.html")


# GET ALL STUDENTS
@app.route("/students", methods=["GET"])
def get_students():

    connection = get_db_connection()

    students = connection.execute(
        "SELECT * FROM students ORDER BY id"
    ).fetchall()

    connection.close()

    return jsonify([dict(student) for student in students])


# GET ONE STUDENT
@app.route("/students/<int:student_id>", methods=["GET"])
def get_student(student_id):

    connection = get_db_connection()

    student = connection.execute(
        "SELECT * FROM students WHERE id = ?",
        (student_id,)
    ).fetchone()

    connection.close()

    if student is None:
        return jsonify({"error": "Student not found"}), 404

    return jsonify(dict(student))


# ADD STUDENT
@app.route("/students", methods=["POST"])
def add_student():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Please provide valid JSON data"}), 400

    student_id = data.get("id")
    name = data.get("name")
    course = data.get("course")

    if student_id is None or isinstance(student_id, bool):
        return jsonify({"error": "Student ID is required"}), 400

    try:
        student_id = int(student_id)
    except (ValueError, TypeError):
        return jsonify({"error": "Student ID must be a number"}), 400

    if student_id <= 0:
        return jsonify({"error": "Student ID must be positive"}), 400

    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "Student name is required"}), 400

    if not isinstance(course, str) or not course.strip():
        return jsonify({"error": "Course is required"}), 400

    connection = get_db_connection()

    try:
        connection.execute(
            "INSERT INTO students (id, name, course) VALUES (?, ?, ?)",
            (student_id, name.strip(), course.strip())
        )

        connection.commit()

    except sqlite3.IntegrityError:
        connection.close()
        return jsonify({"error": "Student ID already exists"}), 409

    connection.close()

    return jsonify({"message": "Student added successfully"}), 201


# UPDATE STUDENT
@app.route("/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Please provide valid JSON data"}), 400

    name = data.get("name")
    course = data.get("course")

    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "Student name is required"}), 400

    if not isinstance(course, str) or not course.strip():
        return jsonify({"error": "Course is required"}), 400

    connection = get_db_connection()

    result = connection.execute(
        """
        UPDATE students
        SET name = ?, course = ?
        WHERE id = ?
        """,
        (name.strip(), course.strip(), student_id)
    )

    connection.commit()
    connection.close()

    if result.rowcount == 0:
        return jsonify({"error": "Student not found"}), 404

    return jsonify({"message": "Student updated successfully"})


# DELETE STUDENT
@app.route("/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):

    connection = get_db_connection()

    result = connection.execute(
        "DELETE FROM students WHERE id = ?",
        (student_id,)
    )

    connection.commit()
    connection.close()

    if result.rowcount == 0:
        return jsonify({"error": "Student not found"}), 404

    return jsonify({"message": "Student deleted successfully"})


# START APPLICATION
if __name__ == "__main__":
    create_table()
    app.run(debug=True)
