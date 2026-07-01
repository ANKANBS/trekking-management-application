from flask import Flask, render_template, url_for, request, redirect
from app import app
from .models import *
from .database import db
from datetime import datetime, date

#   -------------- Login & Registration --------------   #

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":

        email = request.form.get("email")
        password = request.form.get("password")

        user = User.query.filter_by(email=email).first()

        if not user:
            return "Email not found"

        if user.is_blacklisted:
            return "Account is blacklisted"

        if user.password != password:
            return "Incorrect password"

        if user.role == "staff":

            if user.approval_status == "Rejected":
                return "Your staff registration request has been rejected by the admin."

            if not user.is_approved:
                return "Waiting for admin approval."

            return redirect(url_for("staff", user_id=user.id))

        elif user.role == "admin":
            return redirect(url_for("admin"))

        else:
            return redirect(url_for("user", user_id=user.id))

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        role = request.form.get("role")

        user_name = User.query.filter_by(username=username).first()
        if user_name:
            return "Username already exists"

        user_email = User.query.filter_by(email=email).first()
        if user_email:
            return "Email already exists"

        if role == "staff":
            approved = False
            approval_status = "Pending"

        else:   
            approved = True
            approval_status = "Approved"

        new_user = User(
            username=username,
            email=email,
            password=password,
            role=role,
            is_approved=approved,
            approval_status=approval_status
        )

        db.session.add(new_user)
        db.session.commit()

        return redirect("/")

    return render_template("registration.html") 

#   --------------  --------------   #

#   -------------- Admin --------------   #

@app.route("/admin")
def admin():
    this_user = User.query.filter_by(role="admin").first()

    all_treks = Trek.query.all()

    today = date.today()

    for trek in all_treks:

        if trek.end_date < today:

            trek.status = "Completed"

            for booking in trek.bookings:

                if booking.status == "Booked":
                    booking.status = "Completed"

        elif trek.start_date <= today <= trek.end_date:

            trek.status = "Ongoing"

        else:

            trek.status = "Open"

    db.session.commit()

    total_users = User.query.filter_by(role="user").count()

    total_staff = User.query.filter_by(role="staff").count()

    total_bookings = Booking.query.count()

    bookings = Booking.query.order_by(Booking.booking_date.desc()).all()

    return render_template(
        "admin/admin_dash.html",
        this_user=this_user,
        all_treks=all_treks,
        total_users=total_users,
        total_staff=total_staff,
        total_bookings=total_bookings,
        bookings=bookings
    )


@app.route("/add_trek", methods=["GET", "POST"])
def add_trek():
    if request.method == "POST":

        trek_name = request.form.get("trek_name")
        location = request.form.get("location")
        difficulty = request.form.get("difficulty")

        duration = int(request.form.get("duration"))
        total_slots = int(request.form.get("total_slots"))

        start_date = datetime.strptime(request.form.get("start_date"), "%Y-%m-%d").date()

        end_date = datetime.strptime(request.form.get("end_date"), "%Y-%m-%d").date()

        existing_trek = Trek.query.filter_by(trek_name=trek_name).first()

        if existing_trek:
            return "Trek already exists"

        if end_date < start_date:
            return "End date cannot be before start date"

        if total_slots <= 0:
            return "Total slots must be greater than 0"


        trek = Trek(
            trek_name=trek_name,
            location=location,
            difficulty=difficulty,
            duration=duration,
            total_slots=total_slots,
            available_slots=total_slots,
            start_date=start_date,
            end_date=end_date,
            status="Open"
        )

        db.session.add(trek)
        db.session.commit()

        return redirect("/admin")

    return render_template("admin/add_trek.html")


@app.route("/user_management")
def user_management():

    users = User.query.filter_by(role="user").all()

    return render_template("admin/user_management.html", users=users)


@app.route("/blacklist_user/<int:user_id>")
def blacklist_user(user_id):

    user = User.query.get_or_404(user_id)

    user.is_blacklisted = True

    db.session.commit()

    return redirect("/user_management")


@app.route("/unblacklist_user/<int:user_id>")
def unblacklist_user(user_id):

    user = User.query.get_or_404(user_id)

    user.is_blacklisted = False

    db.session.commit()

    return redirect("/user_management")


@app.route("/staff_management")
def staff_management():

    staffs = User.query.filter_by(role="staff").all()

    return render_template("admin/staff_management.html", staffs=staffs)


@app.route("/approve_staff/<int:user_id>")
def approve_staff(user_id):

    staff = User.query.get_or_404(user_id)

    staff.is_approved = True
    staff.approval_status = "Approved"

    db.session.commit()

    return redirect("/staff_management")


@app.route("/reject_staff/<int:user_id>")
def reject_staff(user_id):

    staff = User.query.get_or_404(user_id)

    staff.is_approved = False
    staff.approval_status = "Rejected"

    db.session.commit()

    return redirect("/staff_management")


@app.route("/blacklist_staff/<int:user_id>")
def blacklist_staff(user_id):

    staff = User.query.get_or_404(user_id)

    staff.is_blacklisted = True

    db.session.commit()

    return redirect("/staff_management")


@app.route("/unblacklist_staff/<int:user_id>")
def unblacklist_staff(user_id):

    staff = User.query.get_or_404(user_id)

    staff.is_blacklisted = False

    db.session.commit()

    return redirect("/staff_management")


@app.route("/assign_staff/<int:staff_id>", methods=["GET", "POST"])
def assign_staff(staff_id):

    staff = User.query.get_or_404(staff_id)

    treks = Trek.query.all()

    if request.method == "POST":

        trek_id = request.form.get("trek_id")

        trek = Trek.query.get_or_404(trek_id)

        trek.staff_id = staff.id

        db.session.commit()

        return redirect("/staff_management")

    return render_template("admin/assign_staff.html", staff=staff, treks=treks)


@app.route("/edit_trek/<int:trek_id>", methods=["GET", "POST"])
def edit_trek(trek_id):

    trek = Trek.query.get_or_404(trek_id)

    if request.method == "POST":

        trek.location = request.form.get("location")
        trek.difficulty = request.form.get("difficulty")
        trek.duration = int(request.form.get("duration"))
        trek.total_slots = int(request.form.get("total_slots"))
        booked_count = Booking.query.filter_by(
            trek_id=trek.trek_id,
            status="Booked"
        ).count()

        trek.available_slots = trek.total_slots - booked_count

        trek.start_date = datetime.strptime(request.form.get("start_date"), "%Y-%m-%d").date()

        trek.end_date = datetime.strptime(request.form.get("end_date"), "%Y-%m-%d").date()

        today = date.today()

        if trek.end_date < today:
            trek.status = "Completed"

        elif trek.start_date <= today <= trek.end_date:
            trek.status = "Ongoing"

        else:
            trek.status = "Open"

        db.session.commit()

        return redirect("/admin")

    return render_template("admin/edit_trek.html", trek=trek)


@app.route("/delete_trek/<int:trek_id>")
def delete_trek(trek_id):

    trek = Trek.query.get_or_404(trek_id)

    Booking.query.filter_by(trek_id=trek_id).delete(synchronize_session=False)

    db.session.delete(trek)
    db.session.commit()

    return redirect("/admin")


#   ----------- End of Admin page --------------   # 


#   ----------- User page ------------- #

@app.route("/user/<int:user_id>")
def user(user_id):

    this_user = User.query.get_or_404(user_id)

    if this_user.role != "user":
        return redirect("/")

    available_treks = Trek.query.filter_by(status="Open").all()

    my_bookings = Booking.query.filter_by(
        user_id=this_user.id,
        status="Booked"
    ).all()

    booking_history = Booking.query.filter(
        Booking.user_id == this_user.id,
        Booking.status != "Booked"
    ).all()

    completed_treks = Booking.query.filter_by(
        user_id=this_user.id,
        status="Completed"
    ).count()

    return render_template(
        "user/user_dash.html",
        this_user=this_user,
        available_treks=available_treks,
        my_bookings=my_bookings,
        booking_history=booking_history,
        completed_treks=completed_treks
    )


@app.route("/book/<int:user_id>/<int:trek_id>")
def book_trek(user_id, trek_id):

    this_user = User.query.get_or_404(user_id)

    if this_user.role != "user":
        return redirect("/")

    trek = Trek.query.get_or_404(trek_id)

    if trek.status != "Open":
        return "This trek is not open for booking."

    if trek.available_slots <= 0:
        return "No slots available."

    existing_booking = Booking.query.filter_by(
        user_id=this_user.id,
        trek_id=trek.trek_id,
        status="Booked"
    ).first()

    if existing_booking:
        return "You have already booked this trek."

    booking = Booking(
        user_id=this_user.id,
        trek_id=trek.trek_id,
        status="Booked"
    )

    db.session.add(booking)

    trek.available_slots -= 1

    db.session.commit()

    return redirect(url_for("user", user_id=this_user.id))


@app.route("/cancel_booking/<int:user_id>/<int:booking_id>")
def cancel_booking(user_id, booking_id):

    this_user = User.query.get_or_404(user_id)

    if this_user.role != "user":
        return redirect("/")

    booking = Booking.query.get_or_404(booking_id)

    if booking.user_id != this_user.id:
        return "Unauthorized"

    if booking.status == "Booked":

        booking.status = "Cancelled"

        booking.trek.available_slots += 1

        db.session.commit()

    return redirect(url_for("user", user_id=this_user.id))


#   ----------- End of User page --------------   # 

#   ----------- Staff page ------------- #

@app.route("/staff/<int:user_id>")
def staff(user_id):

    this_staff = User.query.get_or_404(user_id)

    if this_staff.role != "staff":
        return redirect("/")

    assigned_treks = Trek.query.filter_by(
        staff_id=this_staff.id
    ).all()

    total_trekkers = 0

    ongoing_treks = 0
    completed_treks = 0

    for trek in assigned_treks:

        if trek.status == "Ongoing":
            ongoing_treks += 1

        elif trek.status == "Completed":
            completed_treks += 1

        for booking in trek.bookings:

            if booking.status == "Booked":
                total_trekkers += 1

    return render_template(
        "staff/trek_staff_dash.html",
        this_user=this_staff,
        assigned_treks=assigned_treks,
        total_trekkers=total_trekkers,
        ongoing_treks=ongoing_treks,
        completed_treks=completed_treks
    )


@app.route("/participants/<int:trek_id>")
def participants(trek_id):

    trek = Trek.query.get_or_404(trek_id)

    participants = Booking.query.filter_by(
        trek_id=trek_id,
        status="Booked"
    ).all()

    return render_template(
        "staff/participants.html",
        trek=trek,
        participants=participants
    )

@app.route("/update_trek/<int:trek_id>", methods=["GET", "POST"])
def update_trek(trek_id):

    trek = Trek.query.get_or_404(trek_id)

    if request.method == "POST":

        trek.available_slots = int(request.form.get("available_slots"))

        trek.status = request.form.get("status")

        db.session.commit()

        return redirect(url_for("staff", user_id=trek.staff_id))

    return render_template(
        "staff/update_trek.html",
        trek=trek
    )



#   ----------- End of Staff page --------------   # 


@app.route("/search")
def search():

    keyword = request.args.get("search")

    if not keyword:
        return redirect("/admin")

    keyword = keyword.lower()

    treks = []
    users = []
    staffs = []

    for trek in Trek.query.all():

        if (
            keyword in trek.trek_name.lower()
            or keyword in trek.location.lower()
        ):
            treks.append(trek)

    for user in User.query.filter_by(role="user").all():

        if (
            keyword in user.username.lower()
            or keyword in user.email.lower()
        ):
            users.append(user)

    for staff in User.query.filter_by(role="staff").all():

        if (
            keyword in staff.username.lower()
            or keyword in staff.email.lower()
        ):
            staffs.append(staff)

    return render_template("admin/search.html", keyword=keyword, treks=treks, users=users, staffs=staffs)


@app.route("/logout")
def logout():

    return redirect("/")

