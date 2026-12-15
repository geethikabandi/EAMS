import streamlit as st
import sqlite3
import pandas as pd
import io

st.set_page_config(
    page_title="Exam Hall Scheduler",
    page_icon="🎓",
    layout="wide"
)

# Connect to database
conn = sqlite3.connect("exam_scheduler.db")
cursor = conn.cursor()

# Create students table
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    roll_no TEXT UNIQUE,
    name TEXT,
    department TEXT,
    year TEXT
)
""")
conn.commit()
# Create faculty table
cursor.execute("""
CREATE TABLE IF NOT EXISTS faculty (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    faculty_id TEXT UNIQUE,
    name TEXT,
    department TEXT,
    availability TEXT
)
""")
conn.commit()
# Create examination halls table
cursor.execute("""
CREATE TABLE IF NOT EXISTS halls (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hall_id TEXT UNIQUE,
    hall_name TEXT,
    building TEXT,
    capacity INTEGER
)
""")
conn.commit()
# Create exams table
cursor.execute("""
CREATE TABLE IF NOT EXISTS exams (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    exam_name TEXT,
    subject TEXT,
    exam_date TEXT,
    session TEXT
)
""")
conn.commit()
# Create invigilation duties table
cursor.execute("""
CREATE TABLE IF NOT EXISTS duties (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    exam_id INTEGER,
    faculty_id TEXT,
    hall_name TEXT,
    exam_date TEXT,
    session TEXT,
    UNIQUE(faculty_id, exam_date, session)
)
""")
conn.commit()
# Create seating allocation table
cursor.execute("""
CREATE TABLE IF NOT EXISTS seating (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    exam_id INTEGER,
    roll_no TEXT,
    hall_name TEXT,
    UNIQUE(exam_id, roll_no)
)
""")
conn.commit()

st.title("🎓 Exam Hall Allocation System")
st.markdown("""
<style>
[data-testid="stSidebar"] {
    background-color: #183153;
}

[data-testid="stSidebar"] * {
    color: #ffffff;
}

[data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] {
    background-color: #ffffff;
}

[data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] * {
    color: #183153;
}

[data-testid="stSidebar"] hr {
    border-color: #b59a5b;
}
</style>
""", unsafe_allow_html=True)

st.sidebar.markdown("""
<div style="text-align:center; padding:20px 5px;">
    <h2 style="color:#ffffff;">EAMS</h2>
    <p style="color:#d6c49a;">EXAMINATION ADMINISTRATION MANAGEMENT SYSTEM</p>
    <hr style="border:1px solid #b59a5b;">
</div>
""", unsafe_allow_html=True)

menu = st.sidebar.selectbox(
    "Select Module",
    [
        "Dashboard",
        "Student Management",
        "Faculty Management",
        "Hall Management",
        "Exam Management",
        "Seating Allocation",
        "Invigilation Duty",
        "Reports & Downloads"

    ]
)
if menu == "Dashboard":

    st.markdown("""
    <style>
    .main-title {
        font-size: 32px;
        font-weight: 700;
        color: #183153;
        letter-spacing: 0.5px;
    }
    .subtitle {
        color: #718096;
        font-size: 15px;
        margin-bottom: 25px;
    }
    .stat-card {
        background: #ffffff;
        border: 1px solid #e3e7ed;
        border-top: 4px solid #b59a5b;
        border-radius: 7px;
        padding: 22px;
        min-height: 115px;
    }
    .stat-label {
        color: #68778a;
        font-size: 14px;
    }
    .stat-value {
        color: #183153;
        font-size: 30px;
        font-weight: 700;
        margin-top: 8px;
    }
    .section-title {
        color: #183153;
        font-size: 21px;
        font-weight: 600;
    }
    </style>
    """, unsafe_allow_html=True)

    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM faculty")
    total_faculty = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM halls")
    total_halls = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM exams")
    total_exams = cursor.fetchone()[0]

    st.markdown(
        '<div class="main-title">EXAMINATION ADMINISTRATION</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Hall Allocation & Invigilation Management System</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown(
        '<div class="section-title">Institution Overview</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3, col4 = st.columns(4)

    stats = [
        (col1, "REGISTERED STUDENTS", total_students),
        (col2, "FACULTY MEMBERS", total_faculty),
        (col3, "EXAMINATION HALLS", total_halls),
        (col4, "SCHEDULED EXAMS", total_exams)
    ]

    for column, label, value in stats:
        with column:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-label">{label}</div>
                <div class="stat-value">{value}</div>
            </div>
            """, unsafe_allow_html=True)

    st.write("")

    st.markdown(
        '<div class="section-title">System Statistics</div>',
        unsafe_allow_html=True
    )

    chart_data = pd.DataFrame({
        "Category": ["Students", "Faculty", "Halls", "Exams"],
        "Records": [
            total_students,
            total_faculty,
            total_halls,
            total_exams
        ]
    })

    st.bar_chart(
        chart_data,
        x="Category",
        y="Records"
    )

    st.divider()

    st.markdown(
        '<div class="section-title">Administration Modules</div>',
        unsafe_allow_html=True
    )

    left, right = st.columns(2)

    with left:
        st.markdown("**01 — Student Management**")
        st.caption("Maintain student registration records.")

        st.markdown("**02 — Faculty Management**")
        st.caption("Manage faculty information and availability.")

        st.markdown("**03 — Hall Management**")
        st.caption("Maintain examination halls and capacities.")

        st.markdown("**04 — Exam Management**")
        st.caption("Schedule examinations and sessions.")

    with right:
        st.markdown("**05 — Seating Allocation**")
        st.caption("Allocate students according to hall capacity.")

        st.markdown("**06 — Invigilation Management**")
        st.caption("Assign faculty to examination halls.")

        st.markdown("**07 — Reports & Downloads**")
        st.caption("Generate and export administration reports.")
elif menu == "Student Management":
    st.header("👨‍🎓 Student Management")

    with st.form("student_form"):
        roll_no = st.text_input("Roll Number")
        name = st.text_input("Student Name")
        department = st.text_input("Department")
        year = st.selectbox(
            "Year",
            ["1st Year", "2nd Year", "3rd Year", "4th Year"]
        )

        submitted = st.form_submit_button("Add Student")

        if submitted:
            if roll_no.strip() and name.strip() and department.strip():
                try:
                    cursor.execute(
                        """INSERT INTO students
                        (roll_no, name, department, year)
                        VALUES (?, ?, ?, ?)""",
                        (roll_no.strip(), name.strip(),
                         department.strip(), year)
                    )
                    conn.commit()
                    st.success("Student added successfully!")
                except sqlite3.IntegrityError:
                    st.error("This roll number already exists.")
            else:
                st.warning("Please fill in all the details.")

    st.subheader("Registered Students")

    students = pd.read_sql_query(
        "SELECT * FROM students", conn
    )

    st.dataframe(students, use_container_width=True)
    st.subheader("Edit or Delete Student")

    if not students.empty:
        action = st.radio(
            "Choose an action",
            ["Edit Student", "Delete Student"],
            horizontal=True,
            key="student_action"
        )

        selected_roll = st.selectbox(
            "Select Roll Number",
            students["roll_no"].astype(str).tolist(),
            key="student_roll"
        )

        selected_student = students[
            students["roll_no"].astype(str) == selected_roll
        ].iloc[0]

        if action == "Edit Student":
            with st.form("edit_student_form"):
                new_name = st.text_input(
                    "Student Name",
                    value=str(selected_student["name"])
                )
                new_department = st.text_input(
                    "Department",
                    value=str(selected_student["department"])
                )
                new_year = st.selectbox(
                    "Year",
                    ["1st Year", "2nd Year", "3rd Year", "4th Year"],
                    index=["1st Year", "2nd Year", "3rd Year", "4th Year"].index(
                        str(selected_student["year"])
                    )
                )

                update_button = st.form_submit_button("Update Student")

                if update_button:
                    if new_name.strip() and new_department.strip():
                        cursor.execute(
                            """UPDATE students
                            SET name=?, department=?, year=?
                            WHERE roll_no=?""",
                            (
                                new_name.strip(),
                                new_department.strip(),
                                new_year,
                                selected_roll
                            )
                        )
                        conn.commit()
                        st.success("Student updated successfully!")
                        st.rerun()
                    else:
                        st.warning("Please fill in all details.")

        elif action == "Delete Student":
            confirm = st.checkbox(
                "I confirm that I want to delete this student",
                key="confirm_student_delete"
            )

            if st.button("Delete Student", key="delete_student_button"):
                if confirm:
                    cursor.execute(
                        "DELETE FROM seating WHERE roll_no=?",
                        (selected_roll,)
                    )
                    cursor.execute(
                        "DELETE FROM students WHERE roll_no=?",
                        (selected_roll,)
                    )
                    conn.commit()
                    st.success("Student deleted successfully!")
                    st.rerun()
                else:
                    st.warning("Please confirm before deleting.")

    else:
        st.info("No students available to edit or delete.")
elif menu == "Faculty Management":
    st.header("👩‍🏫 Faculty Management")

    with st.form("faculty_form"):
        faculty_id = st.text_input("Faculty ID")
        faculty_name = st.text_input("Faculty Name")
        faculty_department = st.text_input("Department")
        availability = st.selectbox(
            "Availability",
            ["Available", "Not Available"]
        )

        submitted = st.form_submit_button("Add Faculty")

        if submitted:
            if faculty_id.strip() and faculty_name.strip() and faculty_department.strip():
                try:
                    cursor.execute(
                        """INSERT INTO faculty
                        (faculty_id, name, department, availability)
                        VALUES (?, ?, ?, ?)""",
                        (faculty_id.strip(), faculty_name.strip(),
                         faculty_department.strip(), availability)
                    )
                    conn.commit()
                    st.success("Faculty added successfully!")
                except sqlite3.IntegrityError:
                    st.error("Faculty ID already exists.")
            else:
                st.warning("Please fill in all details.")

    st.subheader("Registered Faculty")

    faculty = pd.read_sql_query(
        "SELECT * FROM faculty", conn
    )

    st.dataframe(faculty, use_container_width=True)
    st.subheader("Edit or Delete Faculty")

    if not faculty.empty:
        action = st.radio(
            "Choose an action",
            ["Edit Faculty", "Delete Faculty"],
            horizontal=True,
            key="faculty_action"
        )

        selected_id = st.selectbox(
            "Select Faculty ID",
            faculty["faculty_id"].astype(str).tolist(),
            key="faculty_selected_id"
        )

        selected_faculty = faculty[
            faculty["faculty_id"].astype(str) == selected_id
        ].iloc[0]

        if action == "Edit Faculty":
            with st.form("edit_faculty_form"):
                new_name = st.text_input(
                    "Faculty Name",
                    value=str(selected_faculty["name"])
                )

                new_department = st.text_input(
                    "Department",
                    value=str(selected_faculty["department"])
                )

                new_availability = st.selectbox(
                    "Availability",
                    ["Available", "Not Available"],
                    index=(
                        0 if str(selected_faculty["availability"]) == "Available"
                        else 1
                    )
                )

                update_faculty = st.form_submit_button("Update Faculty")

                if update_faculty:
                    if new_name.strip() and new_department.strip():
                        cursor.execute(
                            """UPDATE faculty
                            SET name=?, department=?, availability=?
                            WHERE faculty_id=?""",
                            (
                                new_name.strip(),
                                new_department.strip(),
                                new_availability,
                                selected_id
                            )
                        )
                        conn.commit()
                        st.success("Faculty updated successfully!")
                        st.rerun()
                    else:
                        st.warning("Please fill in all details.")

        elif action == "Delete Faculty":
            confirm = st.checkbox(
                "I confirm that I want to delete this faculty member",
                key="confirm_faculty_delete"
            )

            if st.button("Delete Faculty", key="delete_faculty_button"):
                if confirm:
                    cursor.execute(
                        "DELETE FROM faculty WHERE faculty_id=?",
                        (selected_id,)
                    )
                    conn.commit()
                    st.success("Faculty deleted successfully!")
                    st.rerun()
                else:
                    st.warning("Please confirm before deleting.")

    else:
        st.info("No faculty records available.")
elif menu == "Hall Management":
    st.header("🏫 Examination Hall Management")

    with st.form("hall_form"):
        hall_id = st.text_input("Hall ID")
        hall_name = st.text_input("Hall Name")
        building = st.text_input("Building / Block")
        capacity = st.number_input(
            "Seating Capacity",
            min_value=1,
            step=1
        )

        submitted = st.form_submit_button("Add Hall")

        if submitted:
            if hall_id.strip() and hall_name.strip() and building.strip():
                try:
                    cursor.execute(
                        """INSERT INTO halls
                        (hall_id, hall_name, building, capacity)
                        VALUES (?, ?, ?, ?)""",
                        (hall_id.strip(), hall_name.strip(),
                         building.strip(), int(capacity))
                    )
                    conn.commit()
                    st.success("Hall added successfully!")
                except sqlite3.IntegrityError:
                    st.error("Hall ID already exists.")
            else:
                st.warning("Please fill in all details.")

    st.subheader("Registered Examination Halls")

    halls = pd.read_sql_query(
        "SELECT * FROM halls", conn
    )

    st.dataframe(halls, use_container_width=True)
    if not halls.empty:
        st.divider()
        st.subheader("Edit or Delete Hall")

        selected_hall_id = st.selectbox(
            "Select Hall ID",
            halls["hall_id"].astype(str).tolist(),
            key="hall_manage_select"
        )

        selected_hall = halls[
            halls["hall_id"].astype(str) == selected_hall_id
        ].iloc[0]

        with st.form("hall_edit_form"):
            new_hall_id = st.text_input(
                "Hall ID",
                value=str(selected_hall["hall_id"])
            )

            new_hall_name = st.text_input(
                "Hall Name",
                value=str(selected_hall["hall_name"])
            )

            new_building = st.text_input(
                "Building / Block",
                value=str(selected_hall["building"])
            )

            new_capacity = st.number_input(
                "Seating Capacity",
                min_value=1,
                step=1,
                value=int(selected_hall["capacity"])
            )

            update_hall = st.form_submit_button("Update Hall")

            if update_hall:
                if new_hall_id.strip() and new_hall_name.strip() and new_building.strip():
                    try:
                        cursor.execute(
                            """UPDATE halls
                            SET hall_id=?, hall_name=?, building=?, capacity=?
                            WHERE id=?""",
                            (
                                new_hall_id.strip(),
                                new_hall_name.strip(),
                                new_building.strip(),
                                int(new_capacity),
                                int(selected_hall["id"])
                            )
                        )

                        cursor.execute(
                            "UPDATE seating SET hall_name=? WHERE hall_name=?",
                            (new_hall_name.strip(), selected_hall["hall_name"])
                        )

                        cursor.execute(
                            "UPDATE duties SET hall_name=? WHERE hall_name=?",
                            (new_hall_name.strip(), selected_hall["hall_name"])
                        )

                        conn.commit()
                        st.success("Hall updated successfully!")
                        st.rerun()

                    except sqlite3.IntegrityError:
                        conn.rollback()
                        st.error("This Hall ID already exists.")
                else:
                    st.warning("Please fill in all details.")

        confirm_hall_delete = st.checkbox(
            "I confirm that I want to delete this hall",
            key="confirm_hall_delete"
        )

        if st.button(
            "Delete Hall",
            key="delete_hall_button",
            disabled=not confirm_hall_delete
        ):
            cursor.execute(
                "DELETE FROM seating WHERE hall_name=?",
                (selected_hall["hall_name"],)
            )

            cursor.execute(
                "DELETE FROM duties WHERE hall_name=?",
                (selected_hall["hall_name"],)
            )

            cursor.execute(
                "DELETE FROM halls WHERE id=?",
                (int(selected_hall["id"]),)
            )

            conn.commit()
            st.success("Hall deleted successfully!")
            st.rerun()

    else:
        st.info("No halls available to edit or delete.")
    
    
elif menu == "Exam Management":
    st.header("📝 Examination Management")

    with st.form("exam_form"):
        exam_name = st.text_input("Examination Name")
        subject = st.text_input("Subject Name")
        exam_date = st.date_input("Examination Date")
        session = st.selectbox(
            "Exam Session",
            ["Morning", "Afternoon"]
        )

        submitted = st.form_submit_button("Add Examination")

        if submitted:
            if exam_name.strip() and subject.strip():
                cursor.execute(
                    """INSERT INTO exams
                    (exam_name, subject, exam_date, session)
                    VALUES (?, ?, ?, ?)""",
                    (exam_name.strip(), subject.strip(),
                     str(exam_date), session)
                )
                conn.commit()
                st.success("Examination added successfully!")
            else:
                st.warning("Please enter examination and subject names.")

    st.subheader("Scheduled Examinations")

    exams = pd.read_sql_query(
        "SELECT * FROM exams", conn
    )

    st.dataframe(exams, use_container_width=True)
    if not exams.empty:
        st.divider()
        st.subheader("Edit or Delete Examination")

        selected_exam_id = st.selectbox(
            "Select Examination",
            exams["id"].tolist(),
            format_func=lambda x: exams.loc[
                exams["id"] == x, "exam_name"
            ].iloc[0],
            key="edit_exam_select"
        )

        selected_exam = exams[
            exams["id"] == selected_exam_id
        ].iloc[0]

        with st.form("edit_exam_form"):
            new_exam_name = st.text_input(
                "Examination Name",
                value=str(selected_exam["exam_name"])
            )

            new_subject = st.text_input(
                "Subject Name",
                value=str(selected_exam["subject"])
            )

            new_exam_date = st.date_input(
                "Examination Date",
                value=pd.to_datetime(selected_exam["exam_date"]).date()
            )

            new_session = st.selectbox(
                "Exam Session",
                ["Morning", "Afternoon"],
                index=(
                    0 if selected_exam["session"] == "Morning" else 1
                )
            )

            update_exam = st.form_submit_button("Update Examination")

            if update_exam:
                if new_exam_name.strip() and new_subject.strip():
                    cursor.execute(
                        """UPDATE exams
                        SET exam_name=?, subject=?, exam_date=?, session=?
                        WHERE id=?""",
                        (
                            new_exam_name.strip(),
                            new_subject.strip(),
                            str(new_exam_date),
                            new_session,
                            int(selected_exam_id)
                        )
                    )
                    conn.commit()
                    st.success("Examination updated successfully!")
                    st.rerun()
                else:
                    st.warning("Please fill in all details.")

        confirm_exam_delete = st.checkbox(
            "I confirm that I want to delete this examination",
            key="confirm_exam_delete"
        )

        if st.button(
            "Delete Examination",
            key="delete_exam_button",
            disabled=not confirm_exam_delete
        ):
            cursor.execute(
                "DELETE FROM seating WHERE exam_id=?",
                (int(selected_exam_id),)
            )
            cursor.execute(
                "DELETE FROM duties WHERE exam_id=?",
                (int(selected_exam_id),)
            )
            cursor.execute(
                "DELETE FROM exams WHERE id=?",
                (int(selected_exam_id),)
            )
            conn.commit()
            st.success("Examination and related records deleted!")
            st.rerun()

    else:
        st.info("No examinations available to edit or delete.")
elif menu == "Seating Allocation":
    st.header("Seating Allocation")

    exams = pd.read_sql_query(
        "SELECT id, exam_name, subject, exam_date, session FROM exams",
        conn
    )

    students = pd.read_sql_query(
        "SELECT roll_no, name, department FROM students ORDER BY roll_no",
        conn
    )

    halls = pd.read_sql_query(
        "SELECT hall_name, capacity FROM halls ORDER BY hall_name",
        conn
    )

    if exams.empty:
        st.warning("Please add an exam first.")
    elif students.empty:
        st.warning("Please register students first.")
    elif halls.empty:
        st.warning("Please add examination halls first.")
    else:
        exam_options = {
            f"{row['exam_name']} - {row['subject']} ({row['exam_date']})":
            row['id']
            for _, row in exams.iterrows()
        }

        selected_exam = st.selectbox(
            "Select Examination",
            list(exam_options.keys())
        )

        exam_id = exam_options[selected_exam]

        total_students = len(students)
        total_capacity = int(halls["capacity"].sum())

        col1, col2 = st.columns(2)
        col1.metric("Total Students", total_students)
        col2.metric("Total Hall Capacity", total_capacity)

        if total_students > total_capacity:
            st.error("Insufficient hall capacity.")
        else:
            if st.button("Generate Seating Allocation"):
                cursor.execute(
                    "DELETE FROM seating WHERE exam_id = ?",
                    (exam_id,)
                )

                allocation = []
                student_index = 0

                for _, hall in halls.iterrows():
                    capacity = int(hall["capacity"])

                    assigned_students = students.iloc[
                        student_index:student_index + capacity
                    ]

                    for seat_number, (_, student) in enumerate(
                        assigned_students.iterrows(), start=1
                    ):
                        cursor.execute("""
                            INSERT INTO seating
                            (exam_id, roll_no, hall_name)
                            VALUES (?, ?, ?)
                        """, (
                            exam_id,
                            student["roll_no"],
                            hall["hall_name"]
                        ))

                        allocation.append({
                            "Roll Number": student["roll_no"],
                            "Student Name": student["name"],
                            "Department": student["department"],
                            "Hall": hall["hall_name"],
                            "Seat Number": seat_number
                        })

                    student_index += len(assigned_students)

                conn.commit()

                st.success("Seating allocation saved successfully!")

                result = pd.DataFrame(allocation)
                st.dataframe(result, use_container_width=True)

                st.download_button(
                    "Download Seating Plan",
                    data=result.to_csv(index=False).encode("utf-8"),
                    file_name="Seating_Plan.csv",
                    mime="text/csv"
                )

        st.divider()
        st.subheader("View Saved Seating Plan")

        saved = pd.read_sql_query("""
            SELECT s.roll_no AS 'Roll Number',
                   st.name AS 'Student Name',
                   s.hall_name AS 'Hall'
            FROM seating s
            LEFT JOIN students st ON s.roll_no = st.roll_no
            WHERE s.exam_id = ?
            ORDER BY s.hall_name, s.roll_no
        """, conn, params=(exam_id,))

        if not saved.empty:
            st.dataframe(saved, use_container_width=True)

    st.divider()
    st.subheader("Manage Seating Allocation")

    selected_roll = st.selectbox(
        "Select Student Roll Number",
        saved["Roll Number"].tolist(),
        key="manage_seating_roll"
    )

    current_hall = saved.loc[
        saved["Roll Number"] == selected_roll, "Hall"
    ].iloc[0]

    hall_list = halls["hall_name"].tolist()

    new_hall = st.selectbox(
        "Select New Hall",
        hall_list,
        index=hall_list.index(current_hall),
        key="new_seating_hall"
    )

    action = st.radio(
        "Choose Action",
        ["Edit Seating", "Delete Seating"],
        key="seating_action"
    )

    if action == "Edit Seating":
        if st.button("Update Seating"):
            cursor.execute("""
                UPDATE seating
                SET hall_name = ?
                WHERE exam_id = ? AND roll_no = ?
            """, (new_hall, exam_id, selected_roll))

            conn.commit()
            st.success("Seating allocation updated successfully!")
            st.rerun()

    else:
        confirm = st.checkbox(
            "Confirm deletion of this seating assignment",
            key="confirm_seating_delete"
        )

        if st.button("Delete Seating"):
            if confirm:
                cursor.execute("""
                    DELETE FROM seating
                    WHERE exam_id = ? AND roll_no = ?
                """, (exam_id, selected_roll))

                conn.commit()
                st.success("Seating assignment deleted!")
                st.rerun()
            else:
                st.warning("Please confirm before deleting.")
        else:
                st.info("No saved seating allocation for this examination yet.")    
elif menu == "Invigilation Duty":
    st.header("Invigilation Duty Management")

    exams = pd.read_sql_query("""
        SELECT id, exam_name, subject, exam_date, session
        FROM exams
    """, conn)

    faculty = pd.read_sql_query("""
        SELECT faculty_id, name, department
        FROM faculty
        WHERE availability = 'Available'
    """, conn)

    halls = pd.read_sql_query("""
        SELECT hall_name FROM halls
        ORDER BY hall_name
    """, conn)

    if exams.empty:
        st.warning("Please schedule an examination first.")

    elif faculty.empty:
        st.warning("No available faculty members found.")

    elif halls.empty:
        st.warning("Please add examination halls first.")

    else:
        exam_options = {
            f"{row['exam_name']} - {row['subject']} ({row['exam_date']})":
            row['id']
            for _, row in exams.iterrows()
        }

        selected_exam = st.selectbox(
            "Select Examination",
            list(exam_options.keys())
        )

        exam_id = exam_options[selected_exam]

        exam_details = exams[exams["id"] == exam_id].iloc[0]
        exam_date = exam_details["exam_date"]
        session = exam_details["session"]

        st.write("**Examination Date:**", exam_date)
        st.write("**Session:**", session)

        assigned = pd.read_sql_query("""
    SELECT faculty_id
    FROM duties
    WHERE exam_date = ?
    AND session = ?
    AND exam_id != ?
""", conn, params=(exam_date, session, exam_id))
        assigned_ids = assigned["faculty_id"].tolist()

        available_faculty = faculty[
            ~faculty["faculty_id"].isin(assigned_ids)
        ]

        st.metric("Available Faculty", len(available_faculty))
        st.metric("Examination Halls", len(halls))

        if len(available_faculty) < len(halls):
            st.error("Not enough available faculty for all examination halls.")

        else:
            if st.button("Generate Invigilation Duties"):

                cursor.execute(
                    "DELETE FROM duties WHERE exam_id = ?",
                    (exam_id,)
                )

                for index, (_, hall) in enumerate(halls.iterrows()):
                    member = available_faculty.iloc[index]

                    cursor.execute("""
                        INSERT INTO duties
                        (exam_id, faculty_id, hall_name, exam_date, session)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        exam_id,
                        member["faculty_id"],
                        hall["hall_name"],
                        exam_date,
                        session
                    ))

                conn.commit()

                st.success("Invigilation duties assigned successfully!")

        st.divider()
        st.subheader("Assigned Invigilation Duties")

        roster = pd.read_sql_query("""
            SELECT d.hall_name AS 'Examination Hall',
                   f.faculty_id AS 'Faculty ID',
                   f.name AS 'Faculty Name',
                   f.department AS 'Department',
                   d.exam_date AS 'Exam Date',
                   d.session AS 'Session'
            FROM duties d
            JOIN faculty f
            ON d.faculty_id = f.faculty_id
            WHERE d.exam_id = ?
            ORDER BY d.hall_name
        """, conn, params=(exam_id,))

        if not roster.empty:
            st.dataframe(roster, use_container_width=True)

            st.download_button(
                "Download Duty Roster",
                data=roster.to_csv(index=False).encode("utf-8"),
                file_name="Invigilation_Duty_Roster.csv",
                mime="text/csv"
            )
        else:
            st.info("No invigilation duties assigned yet.")            
elif menu == "Reports & Downloads":
    st.header("Reports & Downloads")
    st.write("Generate and download official EAMS reports.")

    report_type = st.selectbox(
        "Select Report",
        [
            "Student List",
            "Faculty List",
            "Hall List",
            "Examination Schedule",
            "Seating Allocation Report",
            "Invigilation Duty Roster"
        ]
    )

    if report_type == "Student List":
        report = pd.read_sql_query(
            "SELECT * FROM students", conn
        )

    elif report_type == "Faculty List":
        report = pd.read_sql_query(
            "SELECT * FROM faculty", conn
        )

    elif report_type == "Hall List":
        report = pd.read_sql_query(
            "SELECT * FROM halls", conn
        )

    elif report_type == "Examination Schedule":
        report = pd.read_sql_query(
            "SELECT * FROM exams", conn
        )

    elif report_type == "Seating Allocation Report":
        report = pd.read_sql_query("""
            SELECT e.exam_name AS 'Examination',
                   s.roll_no AS 'Roll Number',
                   st.name AS 'Student Name',
                   s.hall_name AS 'Hall'
            FROM seating s
            JOIN exams e ON s.exam_id = e.id
            JOIN students st ON s.roll_no = st.roll_no
            ORDER BY e.exam_name, s.hall_name
        """, conn)

    else:
        report = pd.read_sql_query("""
            SELECT e.exam_name AS 'Examination',
                   d.hall_name AS 'Hall',
                   f.faculty_id AS 'Faculty ID',
                   f.name AS 'Faculty Name',
                   d.exam_date AS 'Date',
                   d.session AS 'Session'
            FROM duties d
            JOIN exams e ON d.exam_id = e.id
            JOIN faculty f ON d.faculty_id = f.faculty_id
            ORDER BY d.exam_date, d.session
        """, conn)

    st.divider()

    if not report.empty:
        st.metric("Total Records", len(report))
        st.dataframe(report, use_container_width=True)

        col1, col2 = st.columns(2)

        with col1:
            output = io.BytesIO()
            report.to_excel(output, index=False, engine="openpyxl")

            st.download_button(
           "Download Excel",
            data=output.getvalue(),
            file_name="EAMS_Report.xlsx",
              mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)

        with col2:
            st.download_button(
                "Download CSV",
                data=report.to_csv(index=False).encode("utf-8"),
                file_name="EAMS_Report.csv",
                mime="text/csv"
            )

    else:
        st.info("No records available for this report.")
conn.close()