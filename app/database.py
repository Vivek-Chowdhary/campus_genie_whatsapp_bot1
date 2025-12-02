from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import sessionmaker, declarative_base, relationship

# SQLite database path (relative to project root)
DATABASE_URL = "sqlite:///data/campus_genie.db"

Base = declarative_base()


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    roll_no = Column(String, unique=True, nullable=False)
    course = Column(String, nullable=False)

    # One-to-many relationship
    attendance_records = relationship("Attendance", back_populates="student")
    assignments = relationship("Assignment", back_populates="student")


class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    subject = Column(String, nullable=False)
    percentage = Column(Float, nullable=False)

    student = relationship("Student", back_populates="attendance_records")


class Assignment(Base):
    __tablename__ = "assignments"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    subject = Column(String, nullable=False)
    title = Column(String, nullable=False)
    due_date = Column(String, nullable=True)  # simple string for demo
    # For now, sirf title/due date, file_path optional
    file_path = Column(String, nullable=True)

    student = relationship("Student", back_populates="assignments")


# SQLAlchemy engine & session
engine = create_engine(DATABASE_URL, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine)


def init_db():
    """Create tables & insert demo data if DB empty hai."""
    Base.metadata.create_all(engine)

    session = SessionLocal()
    try:
        # Agar already koi student hai, to data dubara mat daalna
        existing = session.query(Student).first()
        if existing:
            return

        # ---- Demo student ----
        student = Student(
            name="Demo Student",
            roll_no="CS2023-001",
            course="B.Tech CSE",
        )
        session.add(student)
        session.flush()  # taaki student.id mil jaye

        # ---- Demo attendance ----
        attendance_records = [
            Attendance(student_id=student.id, subject="Physics", percentage=82.5),
            Attendance(student_id=student.id, subject="Mathematics", percentage=91.0),
            Attendance(student_id=student.id, subject="DBMS", percentage=75.0),
        ]
        session.add_all(attendance_records)

        # ---- Demo assignments ----
        assignments = [
            Assignment(
                student_id=student.id,
                subject="Physics",
                title="Wave Optics Assignment",
                due_date="2025-12-10",
                file_path=None,  # yahan baad me PDF ka path rakh sakte ho
            ),
            Assignment(
                student_id=student.id,
                subject="DBMS",
                title="ER Diagram for College ERP",
                due_date="2025-12-12",
                file_path=None,
            ),
        ]
        session.add_all(assignments)

        session.commit()
    finally:
        session.close()
