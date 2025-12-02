from flask import Blueprint, request
from twilio.twiml.messaging_response import MessagingResponse

from .database import SessionLocal, Student, Attendance, Assignment

whatsapp_bp = Blueprint("whatsapp_bp", __name__)


def get_demo_student(session):
    """Abhi ke liye simple: pehla student hi current user hai."""
    student = session.query(Student).first()
    return student


@whatsapp_bp.route("/whatsapp", methods=["POST"])
def whatsapp_webhook():
    incoming_msg = (request.values.get("Body", "") or "").strip().lower()
    from_number = request.values.get("From", "")

    resp = MessagingResponse()
    msg = resp.message()

    # DB session
    db = SessionLocal()

    try:
        student = get_demo_student(db)
        if not student:
            msg.body("No student data found in the system yet.")
            return str(resp)

        # ---------- COMMAND HANDLING ----------

        if incoming_msg in ["hi", "hello", "hey"]:
            msg.body(
                "👋 Hey! I'm Campus Genie.\n"
                "Type *menu* to see what I can do for you."
            )

        elif "menu" in incoming_msg or "help" in incoming_msg:
            msg.body(
                "📚 *Campus Genie – Main Menu*\n\n"
                "1️⃣ *attendance* - Check your subject-wise attendance\n"
                "2️⃣ *assignments* - View your pending assignments\n"
                "3️⃣ *profile* - See your basic details\n"
                "4️⃣ *help* - Show this menu again\n\n"
                "Just type any keyword. Example: *attendance*"
            )

        elif "attendance" in incoming_msg:
            records = db.query(Attendance).filter(Attendance.student_id == student.id).all()
            if not records:
                msg.body("No attendance records found yet.")
            else:
                lines = [f"📊 *Attendance Report for {student.name}*"]
                for r in records:
                    lines.append(f"• {r.subject}: {r.percentage:.1f}%")
                msg.body("\n".join(lines))

        elif "assignment" in incoming_msg:
            records = db.query(Assignment).filter(Assignment.student_id == student.id).all()
            if not records:
                msg.body("No assignments found. 🎉 You're free for now!")
            else:
                lines = [f"📝 *Pending Assignments for {student.name}*"]
                for a in records:
                    line = f"• {a.subject}: {a.title}"
                    if a.due_date:
                        line += f" (Due: {a.due_date})"
                    lines.append(line)
                lines.append("\n(Next step: we can attach PDF links too for each assignment.)")
                msg.body("\n".join(lines))

        elif "profile" in incoming_msg or "detail" in incoming_msg:
            msg.body(
                "👤 *Your Profile*\n"
                f"• Name: {student.name}\n"
                f"• Roll No: {student.roll_no}\n"
                f"• Course: {student.course}\n"
                "\nIf this was a real ERP link-up, I would fetch this live from your college database. 😉"
            )

        else:
            msg.body(
                "😕 I didn't understand that.\n"
                "Type *menu* to see all available commands."
            )

        return str(resp)

    finally:
        db.close()
