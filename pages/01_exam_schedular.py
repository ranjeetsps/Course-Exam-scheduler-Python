import streamlit as st
from ortools.sat.python import cp_model
import pandas as pd
from datetime import datetime, timedelta
import time

# UI
st.title("📚 Smart Exam Scheduler")

# Initialize session state for configurations
if "saved_configs" not in st.session_state:
    st.session_state.saved_configs = {}

st.markdown("---")

# Main Configuration
with st.sidebar:
    st.header("⚙️ Configuration")

    # Time Management
    st.subheader("🕐 Time Management")
    start_date = st.date_input("Exam Period Start Date")
    num_days = st.number_input(
        "Number of Exam Days", min_value=1, max_value=30, value=5
    )

    # Predefined time slots
    time_slots = st.multiselect(
        "Select Time Slots",
        ["09:00-12:00", "14:00-17:00", "18:00-21:00"],
        default=["09:00-12:00", "14:00-17:00"],
    )

    buffer_hours = st.number_input(
        "Buffer Hours Between Exams", min_value=0, max_value=24, value=1
    )

    # Basic Setup
    st.subheader("📊 Basic Setup")
    num_courses = st.number_input(
        "Number of Courses", min_value=1, max_value=20, value=6
    )
    num_rooms = st.number_input("Number of Rooms", min_value=1, max_value=10, value=3)
    num_faculty = st.number_input(
        "Number of Faculty", min_value=1, max_value=15, value=4
    )

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    # Faculty Setup
    st.subheader("👨‍🏫 Faculty Setup")
    faculty_data = []

    for i in range(num_faculty):
        with st.expander(f"Faculty {i+1}"):
            name = st.text_input(f"Name", f"Faculty_{i+1}", key=f"fac_name_{i}")
            dept = st.selectbox(
                f"Department",
                ["Computer Science", "Mathematics", "Physics", "Chemistry", "English"],
                key=f"fac_dept_{i}",
            )
            max_exams_per_day = st.number_input(
                f"Max Exams per Day",
                min_value=1,
                max_value=5,
                value=2,
                key=f"fac_max_{i}",
            )

            # Preferred time slots
            preferred_slots = st.multiselect(
                f"Preferred Time Slots",
                time_slots,
                default=time_slots,
                key=f"fac_pref_{i}",
            )

            faculty_data.append(
                {
                    "name": name,
                    "department": dept,
                    "max_per_day": max_exams_per_day,
                    "preferred_slots": preferred_slots,
                }
            )

    # Course Setup
    st.subheader("📚 Course Setup")
    course_data = []
    student_groups = [
        "CS_Year1",
        "CS_Year2",
        "CS_Year3",
        "Math_Year1",
        "Math_Year2",
        "Physics_Year1",
        "Physics_Year2",
    ]

    for i in range(num_courses):
        with st.expander(f"Course {i+1}"):
            col_a, col_b = st.columns(2)

            with col_a:
                course_name = st.text_input(
                    f"Course Name", f"Course_{i+1}", key=f"course_name_{i}"
                )
                students = st.number_input(
                    f"Number of Students",
                    min_value=1,
                    value=30,
                    key=f"course_students_{i}",
                )
                duration = st.selectbox(
                    f"Exam Duration",
                    ["3 hours", "2 hours", "1 hour"],
                    key=f"course_duration_{i}",
                )

            with col_b:
                student_group = st.selectbox(
                    f"Student Group", student_groups, key=f"course_group_{i}"
                )
                room_type = st.selectbox(
                    f"Room Type Required",
                    ["Regular", "Computer Lab", "Physics Lab", "Chemistry Lab"],
                    key=f"course_room_type_{i}",
                )

                # Faculty assignment
                qualified_faculty = st.multiselect(
                    f"Qualified Faculty",
                    [f["name"] for f in faculty_data],
                    key=f"course_faculty_{i}",
                )

            course_data.append(
                {
                    "name": course_name,
                    "students": students,
                    "duration": duration,
                    "student_group": student_group,
                    "room_type": room_type,
                    "qualified_faculty": qualified_faculty,
                }
            )

    # Room Setup
    st.subheader("🏢 Room Setup")
    room_data = []

    for i in range(num_rooms):
        col_a, col_b = st.columns(2)
        with col_a:
            room_name = st.text_input(f"Room Name", f"Room_{i+1}", key=f"room_name_{i}")
            capacity = st.number_input(
                f"Capacity", min_value=1, value=50, key=f"room_cap_{i}"
            )
        with col_b:
            room_type = st.selectbox(
                f"Room Type",
                ["Regular", "Computer Lab", "Physics Lab", "Chemistry Lab"],
                key=f"room_type_{i}",
            )

        room_data.append({"name": room_name, "capacity": capacity, "type": room_type})

with col2:
    # Smart Analytics Preview
    st.subheader("📊 Smart Analytics")

    if course_data and faculty_data and room_data:
        # Workload analysis
        total_exams = len(course_data)
        total_faculty = len(faculty_data)
        total_capacity = sum([f["max_per_day"] for f in faculty_data])
        total_room_capacity = sum([r["capacity"] for r in room_data])
        total_students = sum([c["students"] for c in course_data])

        st.metric("Total Exams", total_exams)
        st.metric("Faculty Capacity/Day", total_capacity)
        st.metric(
            "Room Utilization", f"{(total_students/total_room_capacity)*100:.1f}%"
        )

        # Conflict Detection
        st.subheader("⚠️ Potential Issues")
        issues = []

        # Check if any course has no qualified faculty
        for course in course_data:
            if not course["qualified_faculty"]:
                issues.append(f"❌ {course['name']}: No qualified faculty")

        # Check room type availability
        room_types = [r["type"] for r in room_data]
        for course in course_data:
            if course["room_type"] not in room_types:
                issues.append(
                    f"❌ {course['name']}: Required {course['room_type']} not available"
                )

        # Check capacity issues
        for course in course_data:
            suitable_rooms = [
                r
                for r in room_data
                if r["type"] == course["room_type"]
                and r["capacity"] >= course["students"]
            ]
            if not suitable_rooms:
                issues.append(
                    f"❌ {course['name']}: No suitable room (need {course['students']} seats)"
                )

        if issues:
            for issue in issues[:5]:  # Show max 5 issues
                st.error(issue)
        else:
            st.success("✅ No major issues detected")

        # Scheduling feasibility
        min_days_needed = total_exams / max(1, total_capacity)
        if min_days_needed > num_days:
            st.warning(f"⚠️ May need {min_days_needed:.1f} days minimum")

# Generate Schedule Button
if st.button("🚀 Generate Smart Schedule", type="primary"):
    if not time_slots:
        st.error("Please select at least one time slot")
    elif not any(course["qualified_faculty"] for course in course_data):
        st.error("Please assign faculty to courses")
    else:
        with st.spinner("Generating optimal schedule..."):
            # Build optimization model
            model = cp_model.CpModel()

            # Variables
            num_slots = num_days * len(time_slots)
            exam_slot = {}  # (course_idx, day, slot) -> bool
            exam_room = {}  # (course_idx, room_idx) -> bool
            exam_faculty = {}  # (course_idx, faculty_idx) -> bool

            # Create variables
            for i, course in enumerate(course_data):
                # Time slot variables
                for day in range(num_days):
                    for slot_idx, slot in enumerate(time_slots):
                        exam_slot[(i, day, slot_idx)] = model.NewBoolVar(
                            f"exam_{i}_day_{day}_slot_{slot_idx}"
                        )

                # Room variables (only for suitable rooms)
                for j, room in enumerate(room_data):
                    if (
                        room["type"] == course["room_type"]
                        and room["capacity"] >= course["students"]
                    ):
                        exam_room[(i, j)] = model.NewBoolVar(f"exam_{i}_room_{j}")

                # Faculty variables (only for qualified faculty)
                for k, faculty in enumerate(faculty_data):
                    if faculty["name"] in course["qualified_faculty"]:
                        exam_faculty[(i, k)] = model.NewBoolVar(f"exam_{i}_faculty_{k}")

            # Constraints

            # 1. Each exam scheduled exactly once
            for i in range(num_courses):
                model.AddExactlyOne(
                    [
                        exam_slot[(i, day, slot_idx)]
                        for day in range(num_days)
                        for slot_idx in range(len(time_slots))
                        if (i, day, slot_idx) in exam_slot
                    ]
                )

            # 2. Each exam in exactly one room (only suitable rooms)
            for i in range(num_courses):
                suitable_rooms = []
                for j, room in enumerate(room_data):
                    if (
                        room["type"] == course_data[i]["room_type"]
                        and room["capacity"] >= course_data[i]["students"]
                    ):
                        suitable_rooms.append(exam_room[(i, j)])

                if suitable_rooms:
                    model.AddExactlyOne(suitable_rooms)
                else:
                    # No suitable room found - this will make the problem infeasible
                    st.error(f"No suitable room for {course_data[i]['name']}")

            # 3. Each exam has exactly one qualified faculty
            for i in range(num_courses):
                qualified_vars = []
                for k, faculty in enumerate(faculty_data):
                    if faculty["name"] in course_data[i]["qualified_faculty"]:
                        qualified_vars.append(exam_faculty[(i, k)])

                if qualified_vars:
                    model.AddExactlyOne(qualified_vars)
                else:
                    st.error(f"No qualified faculty for {course_data[i]['name']}")

            # 4. Room conflicts: No two exams in same room at same time
            for day in range(num_days):
                for slot_idx in range(len(time_slots)):
                    for j in range(num_rooms):
                        room_conflicts = []
                        for i in range(num_courses):
                            if (i, j) in exam_room and (i, day, slot_idx) in exam_slot:
                                # Create constraint: if exam i is in room j AND in this time slot
                                both_conditions = model.NewBoolVar(
                                    f"exam_{i}_room_{j}_time_{day}_{slot_idx}"
                                )
                                model.AddBoolAnd(
                                    [exam_slot[(i, day, slot_idx)], exam_room[(i, j)]]
                                ).OnlyEnforceIf(both_conditions)
                                model.AddBoolOr(
                                    [
                                        exam_slot[(i, day, slot_idx)].Not(),
                                        exam_room[(i, j)].Not(),
                                    ]
                                ).OnlyEnforceIf(both_conditions.Not())
                                room_conflicts.append(both_conditions)

                        # At most one exam per room per time slot
                        if len(room_conflicts) > 1:
                            model.Add(sum(room_conflicts) <= 1)

            # 5. Faculty workload: Max exams per day
            for k, faculty in enumerate(faculty_data):
                for day in range(num_days):
                    daily_exams = []
                    for i in range(num_courses):
                        if faculty["name"] in course_data[i]["qualified_faculty"]:
                            for slot_idx in range(len(time_slots)):
                                if (i, day, slot_idx) in exam_slot and (
                                    i,
                                    k,
                                ) in exam_faculty:
                                    # Faculty k teaching exam i on this day
                                    faculty_exam_day = model.NewBoolVar(
                                        f"faculty_{k}_exam_{i}_day_{day}_slot_{slot_idx}"
                                    )
                                    model.AddBoolAnd(
                                        [
                                            exam_slot[(i, day, slot_idx)],
                                            exam_faculty[(i, k)],
                                        ]
                                    ).OnlyEnforceIf(faculty_exam_day)
                                    model.AddBoolOr(
                                        [
                                            exam_slot[(i, day, slot_idx)].Not(),
                                            exam_faculty[(i, k)].Not(),
                                        ]
                                    ).OnlyEnforceIf(faculty_exam_day.Not())
                                    daily_exams.append(faculty_exam_day)

                    if daily_exams:
                        model.Add(sum(daily_exams) <= faculty["max_per_day"])

            # 6. Student group conflicts: Same group can't have simultaneous exams
            for day in range(num_days):
                for slot_idx in range(len(time_slots)):
                    groups_in_slot = {}
                    for i, course in enumerate(course_data):
                        group = course["student_group"]
                        if group not in groups_in_slot:
                            groups_in_slot[group] = []
                        if (i, day, slot_idx) in exam_slot:
                            groups_in_slot[group].append(exam_slot[(i, day, slot_idx)])

                    # Each student group can have at most one exam per time slot
                    for group, exam_vars in groups_in_slot.items():
                        if len(exam_vars) > 1:
                            model.Add(sum(exam_vars) <= 1)

            # 7. Faculty availability: Only schedule in preferred time slots
            for i, course in enumerate(course_data):
                for k, faculty in enumerate(faculty_data):
                    if (
                        faculty["name"] in course["qualified_faculty"]
                        and (i, k) in exam_faculty
                    ):
                        for day in range(num_days):
                            for slot_idx, slot in enumerate(time_slots):
                                if (i, day, slot_idx) in exam_slot:
                                    if slot not in faculty["preferred_slots"]:
                                        # If faculty is assigned to this course, they can't be scheduled in non-preferred slots
                                        model.AddImplication(
                                            exam_faculty[(i, k)],
                                            exam_slot[(i, day, slot_idx)].Not(),
                                        )

            # 8. Buffer time constraint: No same faculty in consecutive slots
            if buffer_hours > 0:
                for k, faculty in enumerate(faculty_data):
                    for day in range(num_days):
                        for slot_idx in range(len(time_slots) - 1):
                            current_slot_exams = []
                            next_slot_exams = []

                            for i in range(num_courses):
                                if (
                                    faculty["name"]
                                    in course_data[i]["qualified_faculty"]
                                ):
                                    if (i, day, slot_idx) in exam_slot and (
                                        i,
                                        k,
                                    ) in exam_faculty:
                                        current_exam = model.NewBoolVar(
                                            f"faculty_{k}_current_{day}_{slot_idx}_{i}"
                                        )
                                        model.AddBoolAnd(
                                            [
                                                exam_slot[(i, day, slot_idx)],
                                                exam_faculty[(i, k)],
                                            ]
                                        ).OnlyEnforceIf(current_exam)
                                        current_slot_exams.append(current_exam)

                                    if (i, day, slot_idx + 1) in exam_slot and (
                                        i,
                                        k,
                                    ) in exam_faculty:
                                        next_exam = model.NewBoolVar(
                                            f"faculty_{k}_next_{day}_{slot_idx + 1}_{i}"
                                        )
                                        model.AddBoolAnd(
                                            [
                                                exam_slot[(i, day, slot_idx + 1)],
                                                exam_faculty[(i, k)],
                                            ]
                                        ).OnlyEnforceIf(next_exam)
                                        next_slot_exams.append(next_exam)

                            # Faculty can't have exams in consecutive slots
                            if current_slot_exams and next_slot_exams:
                                has_current = model.NewBoolVar(
                                    f"faculty_{k}_has_current_{day}_{slot_idx}"
                                )
                                has_next = model.NewBoolVar(
                                    f"faculty_{k}_has_next_{day}_{slot_idx + 1}"
                                )

                                model.Add(sum(current_slot_exams) >= 1).OnlyEnforceIf(
                                    has_current
                                )
                                model.Add(sum(current_slot_exams) == 0).OnlyEnforceIf(
                                    has_current.Not()
                                )
                                model.Add(sum(next_slot_exams) >= 1).OnlyEnforceIf(
                                    has_next
                                )
                                model.Add(sum(next_slot_exams) == 0).OnlyEnforceIf(
                                    has_next.Not()
                                )

                                model.AddBoolOr([has_current.Not(), has_next.Not()])

            # Solve
            solver = cp_model.CpSolver()
            solver.parameters.max_time_in_seconds = 60.0
            status = solver.Solve(model)

            if status in (cp_model.FEASIBLE, cp_model.OPTIMAL):
                st.success("✅ Optimal schedule generated!")

                # Extract solution
                schedule_results = []
                for i, course in enumerate(course_data):
                    scheduled_day = None
                    scheduled_slot_idx = None
                    scheduled_slot = None

                    # Find when this exam is scheduled
                    for day in range(num_days):
                        for slot_idx, slot in enumerate(time_slots):
                            if (i, day, slot_idx) in exam_slot and solver.BooleanValue(
                                exam_slot[(i, day, slot_idx)]
                            ):
                                scheduled_day = day
                                scheduled_slot_idx = slot_idx
                                scheduled_slot = slot
                                break
                        if scheduled_day is not None:
                            break

                    if scheduled_day is not None:
                        # Find assigned room
                        assigned_room = "No Room Assigned"
                        for j, room in enumerate(room_data):
                            if (i, j) in exam_room and solver.BooleanValue(
                                exam_room[(i, j)]
                            ):
                                assigned_room = room["name"]
                                break

                        # Find assigned faculty
                        assigned_faculty = "No Faculty Assigned"
                        for k, faculty in enumerate(faculty_data):
                            if (i, k) in exam_faculty and solver.BooleanValue(
                                exam_faculty[(i, k)]
                            ):
                                assigned_faculty = faculty["name"]
                                break

                        exam_date = start_date + timedelta(days=scheduled_day)
                        schedule_results.append(
                            {
                                "Course": course["name"],
                                "Date": exam_date.strftime("%Y-%m-%d"),
                                "Time": scheduled_slot,
                                "Duration": course["duration"],
                                "Room": assigned_room,
                                "Faculty": assigned_faculty,
                                "Students": course["students"],
                                "Group": course["student_group"],
                            }
                        )

                # Display results
                df = pd.DataFrame(schedule_results)

                # Schedule by date
                st.subheader("📅 Final Exam Schedule")
                for date in sorted(df["Date"].unique()):
                    st.markdown(f"### 📆 {date}")
                    daily_df = df[df["Date"] == date].sort_values("Time")
                    st.dataframe(
                        daily_df.drop("Date", axis=1), use_container_width=True
                    )

                # Analytics Dashboard
                st.markdown("---")
                st.subheader("📊 Schedule Analytics")

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric("Total Exams Scheduled", len(df))
                    st.metric("Days Used", df["Date"].nunique())

                    # Faculty workload
                    faculty_workload = df["Faculty"].value_counts()
                    st.markdown("**Faculty Workload:**")
                    for faculty, count in faculty_workload.items():
                        st.write(f"• {faculty}: {count} exams")

                with col2:
                    # Room utilization
                    room_usage = df["Room"].value_counts()
                    total_slots = num_days * len(time_slots)
                    avg_utilization = (len(df) / (num_rooms * total_slots)) * 100

                    st.metric("Average Room Utilization", f"{avg_utilization:.1f}%")

                    st.markdown("**Room Usage:**")
                    for room, count in room_usage.items():
                        utilization = (count / total_slots) * 100
                        st.write(f"• {room}: {utilization:.1f}%")

                with col3:
                    # Time slot popularity
                    slot_usage = df["Time"].value_counts()
                    st.markdown("**Time Slot Usage:**")
                    for slot, count in slot_usage.items():
                        st.write(f"• {slot}: {count} exams")

                    # Group distribution
                    st.markdown("**Student Groups:**")
                    group_counts = df["Group"].value_counts()
                    for group, count in group_counts.items():
                        st.write(f"• {group}: {count} exams")

                # Efficiency metrics
                st.markdown("---")
                st.subheader("⚡ Efficiency Metrics")

                efficiency_col1, efficiency_col2 = st.columns(2)

                with efficiency_col1:
                    # Check if schedule is well-distributed
                    daily_counts = df["Date"].value_counts()
                    distribution_score = 100 - (
                        daily_counts.std() / daily_counts.mean() * 100
                    )
                    st.metric(
                        "Distribution Score",
                        f"{distribution_score:.1f}%",
                        help="How evenly exams are distributed across days",
                    )

                    # Faculty satisfaction (preferred slots)
                    preferred_count = 0
                    total_assignments = 0
                    for _, row in df.iterrows():
                        for faculty in faculty_data:
                            if faculty["name"] == row["Faculty"]:
                                total_assignments += 1
                                if row["Time"] in faculty["preferred_slots"]:
                                    preferred_count += 1
                                break

                    satisfaction_score = (
                        preferred_count / max(1, total_assignments)
                    ) * 100
                    st.metric(
                        "Faculty Satisfaction",
                        f"{satisfaction_score:.1f}%",
                        help="Percentage of exams in faculty's preferred time slots",
                    )

                with efficiency_col2:
                    # Resource utilization
                    room_efficiency = (
                        len(df) / (num_rooms * num_days * len(time_slots))
                    ) * 100
                    st.metric(
                        "Resource Efficiency",
                        f"{room_efficiency:.1f}%",
                        help="Overall utilization of available time slots and rooms",
                    )

                    # Conflict resolution
                    st.metric(
                        "Conflicts Resolved",
                        "100%",
                        help="All student group and faculty conflicts successfully resolved",
                    )

            else:
                st.error("❌ Could not generate a feasible schedule")
                st.info("**Suggestions:**")
                st.info("• Increase number of exam days")
                st.info("• Add more time slots")
                st.info("• Increase faculty maximum exams per day")
                st.info("• Check room capacity and type requirements")
                st.info("• Verify faculty assignments to courses")

else:
    st.info(
        "Configure your exam parameters and click 'Generate Smart Schedule' to create an optimized timetable."
    )
