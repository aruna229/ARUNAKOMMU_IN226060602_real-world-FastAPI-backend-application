from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Dict

app = FastAPI(title="Gym Management System")

# ----------------------------
# Models
# ----------------------------
class Member(BaseModel):
    id: int
    name: str = Field(..., min_length=2)
    email: str
    membership_type: str

class Trainer(BaseModel):
    id: int
    name: str
    specialization: str

class ClassSession(BaseModel):
    id: int
    name: str
    trainer_id: int
    day: str
    time: str

class Booking(BaseModel):
    id: int
    member_id: int
    class_id: int
    status: str = "Booked"
    attendance_count: int=5

# ----------------------------
# In-memory datasets
# ----------------------------
members: List[Dict] = []
trainers: List[Dict] = []
classes: List[Dict] = []
bookings: List[Dict] = []

# ----------------------------
# Helper functions
# ----------------------------
def find_member(mid: int): return next((m for m in members if m["id"] == mid), None)
def find_trainer(tid: int): return next((t for t in trainers if t["id"] == tid), None)
def find_class(cid: int): return next((c for c in classes if c["id"] == cid), None)
def find_booking(bid: int): return next((b for b in bookings if b["id"] == bid), None)

# ----------------------------
# Endpoints (20 total)
# ----------------------------

# 1. List members
@app.get("/members")
def list_members(): return {"total": len(members), "members": members}

# 2. Register member
@app.post("/members")
def register_member(member: Member):
    if find_member(member.id): raise HTTPException(400, "Member exists")
    members.append(member.dict()); return {"message": "Member registered"}

# 3. Get member by ID
@app.get("/members/{mid}")
def get_member(mid: int):
    m = find_member(mid); 
    if not m: raise HTTPException(404, "Not found")
    return m

# 4. Update member
@app.put("/members/{mid}")
def update_member(mid: int, member: Member):
    m = find_member(mid); 
    if not m: raise HTTPException(404, "Not found")
    m.update(member.dict()); return {"message": "Updated", "member": m}

# 5. Delete member
@app.delete("/members/{mid}")
def delete_member(mid: int):
    m = find_member(mid); 
    if not m: raise HTTPException(404, "Not found")
    members.remove(m); return {"message": "Deleted"}

# 6. List trainers
@app.get("/trainers")
def list_trainers(): return {"total": len(trainers), "trainers": trainers}

# 7. Add trainer
@app.post("/trainers")
def add_trainer(trainer: Trainer):
    if find_trainer(trainer.id): raise HTTPException(400, "Trainer exists")
    trainers.append(trainer.dict()); return {"message": "Trainer added"}

# 8. Create class
@app.post("/classes")
def create_class(class_session: ClassSession):
    if find_class(class_session.id): raise HTTPException(400, "Class exists")
    if not find_trainer(class_session.trainer_id): raise HTTPException(404, "Trainer not found")
    classes.append(class_session.dict()); return {"message": "Class created"}

# 9. Search classes
@app.get("/classes/search")
def search_classes(keyword: str = Query(...)):
    results = [c for c in classes if keyword.lower() in c["name"].lower()]
    return {"results": results}

# 10. List classes
@app.get("/classes")
def list_classes(): return {"total": len(classes), "classes": classes}

# 11. Book class
@app.post("/bookings")
def book_class(booking: Booking):
    if find_booking(booking.id): raise HTTPException(400, "Booking exists")
    if not find_member(booking.member_id): raise HTTPException(404, "Member not found")
    if not find_class(booking.class_id): raise HTTPException(404, "Class not found")
    bookings.append(booking.dict()); return {"message": "Booked"}

# 12. Check-in booking
@app.put("/bookings/checkin/{bid}")
def checkin_booking(bid: int):
    b = find_booking(bid); 
    if not b: raise HTTPException(404, "Not found")
    b["status"] = "Checked-in"; return {"message": "Checked-in"}

# 13. List bookings
@app.get("/bookings")
def list_bookings(): return {"total": len(bookings), "bookings": bookings}

# 14. Cancel booking
@app.delete("/bookings/{bid}")
def cancel_booking(bid: int):
    b = find_booking(bid); 
    if not b: raise HTTPException(404, "Not found")
    bookings.remove(b); return {"message": "Cancelled"}

# 15. Membership summary
@app.get("/reports/members")
def membership_summary(): return {"total_members": len(members)}

# 16. Revenue summary
@app.get("/reports/revenue")
def revenue_summary(): return {"revenue": len(members) * 1000}

# 17. Trainer performance report
@app.get("/reports/trainers")
def trainer_report(): return {"total_trainers": len(trainers)}
####
@app.post("/attendance/{booking_id}")
def mark_attendance(booking_id: int):
    booking = db.get_booking(booking_id)
    booking.attendance_count += 4
    db.save(booking)
    return booking
# 18. Attendance report
@app.get("/reports/attendance")
def attendance_report():
    checked_in = [b for b in bookings if b["status"] == "Checked-in"]
    return {"attendance_count": len(checked_in)}

# 19. Notifications (demo)
@app.get("/notifications")
def notifications(): return {"message": "NEW BATCH IS GOING TO START"}

# 20. System settings (demo)
@app.get("/settings")
def settings(): return {"gym_hours": "6AM - 10PM", "policies": "Standard"}