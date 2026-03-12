from datetime import datetime, date
from bson import ObjectId
from typing import Optional


async def notify_appointment_status_change(db, appointment_id: str, new_status: str, reason: Optional[str] = None):
    """Send notification to patient when appointment status changes"""
    appointment = await db.appointments.find_one({"_id": ObjectId(appointment_id)})
    if not appointment:
        return

    patient_id = appointment["patient_id"]
    doctor_name = appointment.get("doctor_name", "Doctor")
    apt_date = appointment["date"]
    slot = appointment["slot"]
    token_number = appointment.get("token_number", "N/A")

    if new_status == "confirmed":
        message = (
            f"Your appointment with Dr. {doctor_name} has been CONFIRMED for "
            f"{apt_date} ({slot} slot). Token: #{token_number}"
        )
    elif new_status == "cancelled":
        message = (
            f"Your appointment with Dr. {doctor_name} on {apt_date} ({slot} slot) "
            f"has been CANCELLED."
        )
        if reason:
            message += f" Reason: {reason}"
    elif new_status == "completed":
        message = (
            f"Your appointment with Dr. {doctor_name} on {apt_date} ({slot} slot) "
            f"has been marked as COMPLETED."
        )
    else:
        message = f"Appointment status updated to {new_status}"

    await db.patient_notifications.insert_one({
        "patient_id": patient_id,
        "type": "appointment_status_change",
        "status": new_status,
        "message": message,
        "appointment_id": str(appointment_id),
        "token_number": token_number,
        "timestamp": datetime.utcnow(),
        "created_at": datetime.utcnow(),
        "is_read": False
    })


