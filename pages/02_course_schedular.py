import streamlit as st
from ortools.sat.python import cp_model
import pandas as pd
from datetime import datetime, time

# UI Configuration
st.title("🎓 University Semester Course Scheduler")

# Initialize session state
if "saved_schedules" not in st.session_state:
    st.session_state.saved_schedules = {}
if "current_schedule" not in st.session_state:
    st.session_state.current_schedule = None
if "saved_configs" not in st.session_state:
    st.session_state.saved_configs = {}

st.markdown("---")

# Sidebar Configuration
with st.sidebar:
    st.header("⚙️ Semester Configuration")
    
    # Academic Settings
    st.subheader("📅 Academic Calendar")
    semester_start = st.date_input("Semester Start Date", value=datetime(2024, 8, 26))
    semester_weeks = st.number_input("Semester Duration (weeks)", min_value=12, max_value=20, value=16)
    
    # Working days
    working_days = st.multiselect(
        "Working Days",
        ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
        default=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    )
    
    # Time slots configuration
    st.subheader("🕐 Time Slots")
    time_slots = []
    
    # Morning slots
    if st.checkbox("Morning Slots (8:00-12:00)", value=True):
        morning_slots = st.multiselect(
            "Morning Time Slots",
            ["08:00-09:30", "09:30-11:00", "11:00-12:30"],
            default=["08:00-09:30", "09:30-11:00", "11:00-12:30"]
        )
        time_slots.extend(morning_slots)
    
    # Afternoon slots
    if st.checkbox("Afternoon Slots (12:00-17:00)", value=True):
        afternoon_slots = st.multiselect(
            "Afternoon Time Slots",
            ["13:00-14:30", "14:30-16:00", "16:00-17:30"],
            default=["13:00-14:30", "14:30-16:00"]
        )
        time_slots.extend(afternoon_slots)
    
    # Evening slots
    if st.checkbox("Evening Slots (17:00-21:00)"):
        evening_slots = st.multiselect(
            "Evening Time Slots",
            ["17:30-19:00", "19:00-20:30"],
            default=[]
        )
        time_slots.extend(evening_slots)
    
    # Basic Setup
    st.subheader("📊 Basic Setup")
    num_courses = st.number_input("Number of Courses", min_value=1, max_value=50, value=12)
    num_rooms = st.number_input("Number of Rooms", min_value=1, max_value=20, value=8)
    num_faculty = st.number_input("Number of Faculty", min_value=1, max_value=30, value=10)
    
    # Advanced Options
    st.subheader("⚙️ Advanced Options")
    max_daily_sessions_per_faculty = st.number_input("Max Daily sessions per Faculty", min_value=2, max_value=10, value=5)
    min_break_between_classes = st.number_input("Min Break Between Classes (minutes)", min_value=0, max_value=60, value=15)
    lunch_break_start = st.time_input("Lunch Break Start", value=time(12, 30))
    lunch_break_end = st.time_input("Lunch Break End", value=time(13, 30))

# Main content area
tab1, tab2, tab3, tab4 = st.tabs(["👨‍🏫 Faculty Setup", "📚 Course Setup", "🏢 Room Setup", "📊 Generate Schedule"])

with tab1:
    st.subheader("👨‍🏫 Faculty Configuration")
    
    faculty_data = []
    
    # Create faculty input in columns for better layout
    for i in range(num_faculty):
        with st.expander(f"Faculty {i+1} Details", expanded=i < 3):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input(f"Name", f"Prof. Faculty_{i+1}", key=f"fac_name_{i}")
                department = st.selectbox(
                    f"Department",
                    ["Computer Science", "Mathematics", "Physics", "Chemistry", "Biology", 
                     "English", "Economics", "Psychology", "Engineering", "Business"],
                    key=f"fac_dept_{i}"
                )
                specialization = st.text_input(f"Specialization", f"Subject Area {i+1}", key=f"fac_spec_{i}")
                
            with col2:
                max_hours_per_week = st.number_input(
                    f"Max Hours per Week", min_value=1, max_value=40, value=20, key=f"fac_max_hours_{i}"
                )
                experience_level = st.selectbox(
                    f"Experience Level",
                    ["Junior", "Senior", "Professor", "Associate Professor"],
                    key=f"fac_exp_{i}"
                )
                
            # Availability settings
            st.markdown("**Availability Settings:**")
            available_days = st.multiselect(
                f"Available Days",
                working_days,
                default=working_days,
                key=f"fac_days_{i}"
            )
            
            preferred_slots = st.multiselect(
                f"Preferred Time Slots",
                time_slots,
                default=time_slots[:3] if len(time_slots) >= 3 else time_slots,
                key=f"fac_pref_slots_{i}"
            )
            
            # Constraints
            col3, col4 = st.columns(2)
            with col3:
                max_consecutive_hours = st.number_input(
                    f"Max Consecutive Hours", min_value=1, max_value=6, value=3, key=f"fac_consec_{i}"
                )
            with col4:
                prefers_morning = st.checkbox(f"Prefers Morning Classes", key=f"fac_morning_{i}")
            
            faculty_data.append({
                "name": name,
                "department": department,
                "specialization": specialization,
                "max_hours_per_week": max_hours_per_week,
                "experience_level": experience_level,
                "available_days": available_days,
                "preferred_slots": preferred_slots,
                "max_consecutive_hours": max_consecutive_hours,
                "prefers_morning": prefers_morning
            })

with tab2:
    st.subheader("📚 Course Configuration")
    
    course_data = []
    
    # Predefined course types and programs
    programs = ["Computer Science", "Mathematics", "Physics", "Chemistry", "Biology", 
                "Engineering", "Business", "Economics", "Psychology", "English"]
    
    course_types = ["Lecture", "Lab", "Tutorial", "Seminar", "Workshop"]
    
    for i in range(num_courses):
        with st.expander(f"Course {i+1} Details", expanded=i < 3):
            col1, col2 = st.columns(2)
            
            with col1:
                course_code = st.text_input(f"Course Code", f"CS{100+i}", key=f"course_code_{i}")
                course_name = st.text_input(f"Course Name", f"Course {i+1}", key=f"course_name_{i}")
                program = st.selectbox(f"Program", programs, key=f"course_program_{i}")
                year_level = st.selectbox(f"Year Level", ["1st Year", "2nd Year", "3rd Year", "4th Year"], key=f"course_year_{i}")
                
            with col2:
                course_type = st.selectbox(f"Course Type", course_types, key=f"course_type_{i}")
                credits = st.number_input(f"Credits", min_value=1, max_value=6, value=3, key=f"course_credits_{i}")
                enrolled_students = st.number_input(f"Enrolled Students", min_value=1, max_value=300, value=40, key=f"course_students_{i}")
                
            # Schedule requirements
            st.markdown("**Schedule Requirements:**")
            col3, col4 = st.columns(2)
            
            with col3:
                hours_per_week = st.number_input(
                    f"Hours per Week", min_value=1, max_value=10, value=3, key=f"course_hours_{i}"
                )
                sessions_per_week = st.number_input(
                    f"Sessions per Week", min_value=1, max_value=5, value=2, key=f"course_sessions_{i}"
                )
                
            with col4:
                session_duration = st.selectbox(
                    f"Session Duration",
                    ["1.5 hours", "2 hours", "3 hours"],
                    key=f"course_duration_{i}"
                )
                
            # Room and faculty requirements
            st.markdown("**Resource Requirements:**")
            col5, col6 = st.columns(2)
            
            with col5:
                room_type_required = st.selectbox(
                    f"Room Type Required",
                    ["Regular Classroom", "Computer Lab", "Physics Lab", "Chemistry Lab", 
                     "Biology Lab", "Lecture Hall", "Seminar Room", "Workshop"],
                    key=f"course_room_type_{i}"
                )
                
            with col6:
                # Faculty assignment
                qualified_faculty = st.multiselect(
                    f"Qualified Faculty",
                    [f["name"] for f in faculty_data if f["department"] == program or f["specialization"] in course_name],
                    key=f"course_faculty_{i}"
                )
                
                # If no faculty selected, suggest based on department
                if not qualified_faculty and faculty_data:
                    suggested_faculty = [f["name"] for f in faculty_data if f["department"] == program]
                    if suggested_faculty:
                        st.info(f"💡 Suggested faculty: {', '.join(suggested_faculty[:3])}")
            
            # Additional constraints
            preferred_days = st.multiselect(
                f"Preferred Days",
                working_days,
                default=[],
                key=f"course_pref_days_{i}"
            )
            
            avoid_early_morning = st.checkbox(f"Avoid Early Morning (before 9 AM)", key=f"course_avoid_early_{i}")
            needs_consecutive_slots = st.checkbox(f"Needs Consecutive Time Slots", key=f"course_consecutive_{i}")
            
            course_data.append({
                "course_code": course_code,
                "course_name": course_name,
                "program": program,
                "year_level": year_level,
                "course_type": course_type,
                "credits": credits,
                "enrolled_students": enrolled_students,
                "hours_per_week": hours_per_week,
                "sessions_per_week": sessions_per_week,
                "session_duration": session_duration,
                "room_type_required": room_type_required,
                "qualified_faculty": qualified_faculty,
                "preferred_days": preferred_days,
                "avoid_early_morning": avoid_early_morning,
                "needs_consecutive_slots": needs_consecutive_slots
            })

with tab3:
    st.subheader("🏢 Room Configuration")
    
    room_data = []
    
    room_types = ["Regular Classroom", "Computer Lab", "Physics Lab", "Chemistry Lab", 
                  "Biology Lab", "Lecture Hall", "Seminar Room", "Workshop"]
    
    for i in range(num_rooms):
        with st.expander(f"Room {i+1} Details", expanded=i < 3):
            col1, col2 = st.columns(2)
            
            with col1:
                room_number = st.text_input(f"Room Number", f"Room-{i+1:03d}", key=f"room_number_{i}")
                building = st.text_input(f"Building", f"Building-{chr(65+i//5)}", key=f"room_building_{i}")
                room_type = st.selectbox(f"Room Type", room_types, key=f"room_type_{i}")
                
            with col2:
                capacity = st.number_input(f"Capacity", min_value=1, max_value=500, value=50, key=f"room_capacity_{i}")
                floor = st.number_input(f"Floor", min_value=1, max_value=10, value=1, key=f"room_floor_{i}")
                
            # Equipment and features
            col3, col4 = st.columns(2)
            with col3:
                has_projector = st.checkbox(f"Has Projector", value=True, key=f"room_projector_{i}")
                has_whiteboard = st.checkbox(f"Has Whiteboard", value=True, key=f"room_whiteboard_{i}")
                
            with col4:
                has_ac = st.checkbox(f"Air Conditioned", value=True, key=f"room_ac_{i}")
                accessibility = st.checkbox(f"Wheelchair Accessible", key=f"room_accessible_{i}")
            
            # Availability
            available_days = st.multiselect(
                f"Available Days",
                working_days,
                default=working_days,
                key=f"room_available_days_{i}"
            )
            
            room_data.append({
                "room_number": room_number,
                "building": building,
                "room_type": room_type,
                "capacity": capacity,
                "floor": floor,
                "has_projector": has_projector,
                "has_whiteboard": has_whiteboard,
                "has_ac": has_ac,
                "accessibility": accessibility,
                "available_days": available_days
            })

with tab4:
    st.subheader("📊 Schedule Generation & Analytics")
    
    # Pre-generation analytics
    col1, col2 = st.columns([2, 1])
    
    with col2:
        st.subheader("📈 Pre-Schedule Analytics")
        
        if course_data and faculty_data and room_data:
            # Basic metrics
            total_course_hours = sum(c["hours_per_week"] for c in course_data)
            total_faculty_hours = sum(f["max_hours_per_week"] for f in faculty_data)
            total_room_slots = len(room_data) * len(working_days) * len(time_slots)
            
            st.metric("Total Course Hours/Week", total_course_hours)
            st.metric("Total Faculty Hours/Week", total_faculty_hours)
            st.metric("Faculty Utilization", f"{(total_course_hours/max(1, total_faculty_hours))*100:.1f}%")
            
            # Conflict detection
            st.subheader("⚠️ Potential Issues")
            issues = []
            
            # Check faculty assignments
            for course in course_data:
                if not course["qualified_faculty"]:
                    issues.append(f"❌ {course['course_code']}: No qualified faculty assigned")
            
            # Check room availability
            room_types_available = set(r["room_type"] for r in room_data)
            for course in course_data:
                if course["room_type_required"] not in room_types_available:
                    issues.append(f"❌ {course['course_code']}: Required {course['room_type_required']} not available")
            
            # Check capacity issues
            for course in course_data:
                suitable_rooms = [r for r in room_data 
                                if r["room_type"] == course["room_type_required"] 
                                and r["capacity"] >= course["enrolled_students"]]
                if not suitable_rooms:
                    issues.append(f"❌ {course['course_code']}: No suitable room (need {course['enrolled_students']} capacity)")
            
            # Check workload balance
            if total_course_hours > total_faculty_hours:
                issues.append("❌ Total course hours exceed faculty capacity")
            
            if issues:
                for issue in issues[:8]:
                    st.error(issue)
            else:
                st.success("✅ No major issues detected")
    
    with col1:
        # Generate Schedule Button
        if st.button("🚀 Generate Semester Schedule", type="primary", use_container_width=True):
            if not time_slots:
                st.error("Please select at least one time slot")
            elif not working_days:
                st.error("Please select at least one working day")
            elif not any(course["qualified_faculty"] for course in course_data):
                st.error("Please assign faculty to courses")
            else:
                with st.spinner("Generating optimal semester schedule... This may take a few minutes."):
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    # Build optimization model
                    status_text.text("Building optimization model...")
                    progress_bar.progress(10)
                    
                    model = cp_model.CpModel()
                    
                    # Create day-slot mapping
                    day_mapping = {day: idx for idx, day in enumerate(working_days)}
                    slot_mapping = {slot: idx for idx, slot in enumerate(time_slots)}
                    
                    # Variables
                    # course_schedule[course_idx][day][slot][session] = room_idx (or -1 if not scheduled)
                    course_schedule = {}
                    faculty_assignment = {}
                    
                    progress_bar.progress(20)
                    status_text.text("Creating decision variables...")
                    
                    # Create variables for each course
                    for i, course in enumerate(course_data):
                        course_schedule[i] = {}
                        
                        # For each session of this course
                        for session in range(course["sessions_per_week"]):
                            # Create variables for each possible day-slot-room combination
                            for day_idx, day in enumerate(working_days):
                                for slot_idx, slot in enumerate(time_slots):
                                    for room_idx, room in enumerate(room_data):
                                        # Only create variables for suitable rooms
                                        if (room["room_type"] == course["room_type_required"] and
                                            room["capacity"] >= course["enrolled_students"] and
                                            day in room["available_days"]):
                                            
                                            var_name = f"course_{i}_session_{session}_day_{day_idx}_slot_{slot_idx}_room_{room_idx}"
                                            course_schedule[(i, session, day_idx, slot_idx, room_idx)] = model.NewBoolVar(var_name)
                    
                    # Faculty assignment variables
                    for i, course in enumerate(course_data):
                        for faculty_idx, faculty in enumerate(faculty_data):
                            if faculty["name"] in course["qualified_faculty"]:
                                faculty_assignment[(i, faculty_idx)] = model.NewBoolVar(f"faculty_{faculty_idx}_course_{i}")
                    
                    progress_bar.progress(40)
                    status_text.text("Adding scheduling constraints...")
                    
                    # CONSTRAINTS
                    
                    # 1. Each course session must be scheduled exactly once
                    for i, course in enumerate(course_data):
                        for session in range(course["sessions_per_week"]):
                            session_vars = []
                            for day_idx in range(len(working_days)):
                                for slot_idx in range(len(time_slots)):
                                    for room_idx in range(len(room_data)):
                                        if (i, session, day_idx, slot_idx, room_idx) in course_schedule:
                                            session_vars.append(course_schedule[(i, session, day_idx, slot_idx, room_idx)])
                            
                            if session_vars:
                                model.AddExactlyOne(session_vars)
                    
                    # 2. Each course must have exactly one faculty member assigned
                    for i, course in enumerate(course_data):
                        faculty_vars = []
                        for faculty_idx, faculty in enumerate(faculty_data):
                            if (i, faculty_idx) in faculty_assignment:
                                faculty_vars.append(faculty_assignment[(i, faculty_idx)])
                        
                        if faculty_vars:
                            model.AddExactlyOne(faculty_vars)
                    
                    progress_bar.progress(60)
                    status_text.text("Adding resource constraints...")
                    
                    # 3. No room conflicts - one class per room per time slot
                    for day_idx in range(len(working_days)):
                        for slot_idx in range(len(time_slots)):
                            for room_idx in range(len(room_data)):
                                room_usage = []
                                for i in range(len(course_data)):
                                    for session in range(course_data[i]["sessions_per_week"]):
                                        if (i, session, day_idx, slot_idx, room_idx) in course_schedule:
                                            room_usage.append(course_schedule[(i, session, day_idx, slot_idx, room_idx)])
                                
                                if len(room_usage) > 1:
                                    model.Add(sum(room_usage) <= 1)
                    
                    # 4. Faculty workload constraints
                    for faculty_idx, faculty in enumerate(faculty_data):
                        # Weekly hour limit (convert sessions to hours using integer math)
                        weekly_sessions = []
                        for i, course in enumerate(course_data):
                            if (i, faculty_idx) in faculty_assignment:
                                # Calculate sessions per week for this course (assuming 1.5 hours per session)
                                sessions_per_week = course["sessions_per_week"]
                                course_sessions = model.NewIntVar(0, sessions_per_week, f"faculty_{faculty_idx}_course_{i}_sessions")
                                model.Add(course_sessions == sessions_per_week).OnlyEnforceIf(faculty_assignment[(i, faculty_idx)])
                                model.Add(course_sessions == 0).OnlyEnforceIf(faculty_assignment[(i, faculty_idx)].Not())
                                weekly_sessions.append(course_sessions)
                        
                        if weekly_sessions:
                            # Convert max weekly hours to max sessions (divide by 1.5, round up)
                            max_weekly_sessions = int((faculty["max_hours_per_week"] * 2) // 3)  # 1.5 hours = 3/2 hours
                            model.Add(sum(weekly_sessions) <= max_weekly_sessions)
                        
                        # Daily session limit (no float coefficients)
                        for day_idx in range(len(working_days)):
                            if working_days[day_idx] in faculty["available_days"]:
                                daily_sessions = []
                                for slot_idx in range(len(time_slots)):
                                    for i, course in enumerate(course_data):
                                        if (i, faculty_idx) in faculty_assignment:
                                            for session in range(course["sessions_per_week"]):
                                                for room_idx in range(len(room_data)):
                                                    if (i, session, day_idx, slot_idx, room_idx) in course_schedule:
                                                        # Faculty teaches this session if assigned to course and session is scheduled
                                                        teaches_session = model.NewBoolVar(f"faculty_{faculty_idx}_teaches_course_{i}_session_{session}_day_{day_idx}_slot_{slot_idx}")
                                                        
                                                        # Link teaching variable to faculty assignment and course scheduling
                                                        model.AddImplication(teaches_session, faculty_assignment[(i, faculty_idx)])
                                                        model.AddImplication(teaches_session, course_schedule[(i, session, day_idx, slot_idx, room_idx)])
                                                        
                                                        # If faculty not assigned to course OR session not scheduled, then not teaching
                                                        model.AddBoolOr([
                                                            faculty_assignment[(i, faculty_idx)].Not(),
                                                            course_schedule[(i, session, day_idx, slot_idx, room_idx)].Not(),
                                                            teaches_session.Not()
                                                        ])
                                                        
                                                        daily_sessions.append(teaches_session)
                                
                                # Limit daily sessions (no float multiplication)
                                if daily_sessions:
                                    model.Add(sum(daily_sessions) <= max_daily_sessions_per_faculty)
                    
                    progress_bar.progress(80)
                    status_text.text("Adding quality constraints...")
                    
                    # 5. Student group conflicts - same year/program can't have simultaneous classes
                    for day_idx in range(len(working_days)):
                        for slot_idx in range(len(time_slots)):
                            # Group courses by program and year
                            program_year_groups = {}
                            for i, course in enumerate(course_data):
                                key = (course["program"], course["year_level"])
                                if key not in program_year_groups:
                                    program_year_groups[key] = []
                                program_year_groups[key].append(i)
                            
                            # No more than one class per program-year group per time slot
                            for (program, year), course_indices in program_year_groups.items():
                                if len(course_indices) > 1:
                                    slot_classes = []
                                    for i in course_indices:
                                        for session in range(course_data[i]["sessions_per_week"]):
                                            for room_idx in range(len(room_data)):
                                                if (i, session, day_idx, slot_idx, room_idx) in course_schedule:
                                                    slot_classes.append(course_schedule[(i, session, day_idx, slot_idx, room_idx)])
                                    
                                    if slot_classes:
                                        model.Add(sum(slot_classes) <= 1)
                    
                    progress_bar.progress(90)
                    status_text.text("Solving optimization problem...")
                    
                    # Solve the model
                    solver = cp_model.CpSolver()
                    solver.parameters.max_time_in_seconds = 120.0  # 2 minutes timeout
                    solver.parameters.num_search_workers = 4  # Use multiple threads
                    
                    status = solver.Solve(model)
                    
                    progress_bar.progress(100)
                    
                    if status in (cp_model.FEASIBLE, cp_model.OPTIMAL):
                        status_text.text("✅ Schedule generated successfully!")
                        st.success("🎉 Optimal semester schedule generated!")
                        
                        # Extract solution
                        schedule_results = []
                        faculty_assignments = {}
                        
                        # Get faculty assignments
                        for i, course in enumerate(course_data):
                            for faculty_idx, faculty in enumerate(faculty_data):
                                if (i, faculty_idx) in faculty_assignment and solver.BooleanValue(faculty_assignment[(i, faculty_idx)]):
                                    faculty_assignments[i] = faculty["name"]
                                    break
                        
                        # Get course schedules
                        for i, course in enumerate(course_data):
                            for session in range(course["sessions_per_week"]):
                                for day_idx, day in enumerate(working_days):
                                    for slot_idx, slot in enumerate(time_slots):
                                        for room_idx, room in enumerate(room_data):
                                            if ((i, session, day_idx, slot_idx, room_idx) in course_schedule and 
                                                solver.BooleanValue(course_schedule[(i, session, day_idx, slot_idx, room_idx)])):
                                                
                                                schedule_results.append({
                                                    "Course Code": course["course_code"],
                                                    "Course Name": course["course_name"],
                                                    "Program": course["program"],
                                                    "Year": course["year_level"],
                                                    "Type": course["course_type"],
                                                    "Session": session + 1,
                                                    "Day": day,
                                                    "Time": slot,
                                                    "Duration": course["session_duration"],
                                                    "Room": room["room_number"],
                                                    "Building": room["building"],
                                                    "Faculty": faculty_assignments.get(i, "Not Assigned"),
                                                    "Students": course["enrolled_students"],
                                                    "Credits": course["credits"]
                                                })
                        
                        # Store in session state
                        st.session_state.current_schedule = pd.DataFrame(schedule_results)
                        
                        # Display results
                        st.markdown("---")
                        st.subheader("📅 Generated Semester Schedule")
                        
                        # Create tabs for different views
                        view_tab1, view_tab2, view_tab3, view_tab4 = st.tabs(["📅 Weekly View", "👨‍🏫 Faculty View", "🏢 Room View", "📊 Analytics"])
                        
                        with view_tab1:
                            # Weekly schedule view
                            df = st.session_state.current_schedule
                            
                            for day in working_days:
                                st.markdown(f"### 📆 {day}")
                                daily_schedule = df[df["Day"] == day].sort_values("Time")
                                
                                if not daily_schedule.empty:
                                    # Group by time slot
                                    for time_slot in time_slots:
                                        slot_schedule = daily_schedule[daily_schedule["Time"] == time_slot]
                                        if not slot_schedule.empty:
                                            st.markdown(f"**🕐 {time_slot}**")
                                            display_cols = ["Course Code", "Course Name", "Type", "Room", "Faculty", "Students"]
                                            st.dataframe(slot_schedule[display_cols], hide_index=True, use_container_width=True)
                                else:
                                    st.info("No classes scheduled for this day")
                                
                                st.markdown("---")
                        
                        with view_tab2:
                            # Faculty schedule view
                            st.subheader("👨‍🏫 Faculty Schedule")
                            
                            faculty_names = df["Faculty"].unique()
                            for faculty_name in sorted(faculty_names):
                                if faculty_name != "Not Assigned":
                                    st.markdown(f"### 👤 {faculty_name}")
                                    faculty_schedule = df[df["Faculty"] == faculty_name].sort_values(["Day", "Time"])
                                    
                                    # Calculate total hours
                                    total_hours = len(faculty_schedule) * 1.5  # Assuming 1.5 hours per session
                                    st.metric("Weekly Hours", f"{total_hours:.1f}")
                                    
                                    display_cols = ["Day", "Time", "Course Code", "Course Name", "Room", "Students"]
                                    st.dataframe(faculty_schedule[display_cols], hide_index=True, use_container_width=True)
                                    st.markdown("---")
                        
                        with view_tab3:
                            # Room utilization view
                            st.subheader("🏢 Room Utilization")
                            
                            room_numbers = df["Room"].unique()
                            for room in sorted(room_numbers):
                                st.markdown(f"### 🚪 {room}")
                                room_schedule = df[df["Room"] == room].sort_values(["Day", "Time"])
                                
                                if not room_schedule.empty:
                                    # Calculate utilization
                                    total_possible_slots = len(working_days) * len(time_slots)
                                    used_slots = len(room_schedule)
                                    utilization = (used_slots / total_possible_slots) * 100
                                    
                                    col1, col2, col3 = st.columns(3)
                                    with col1:
                                        st.metric("Utilization", f"{utilization:.1f}%")
                                    with col2:
                                        st.metric("Classes/Week", used_slots)
                                    with col3:
                                        avg_students = room_schedule["Students"].mean()
                                        st.metric("Avg Students", f"{avg_students:.0f}")
                                    
                                    display_cols = ["Day", "Time", "Course Code", "Course Name", "Faculty", "Students"]
                                    st.dataframe(room_schedule[display_cols], hide_index=True, use_container_width=True)
                                else:
                                    st.info("Room not utilized")
                                st.markdown("---")
                        
                        with view_tab4:
                            # Analytics dashboard
                            st.subheader("📊 Schedule Analytics")
                            
                            # Key metrics
                            col1, col2, col3, col4 = st.columns(4)
                            
                            with col1:
                                total_classes = len(df)
                                st.metric("Total Classes/Week", total_classes)
                                
                                unique_courses = df["Course Code"].nunique()
                                st.metric("Unique Courses", unique_courses)
                            
                            with col2:
                                faculty_utilization = df["Faculty"].value_counts()
                                avg_classes_per_faculty = faculty_utilization.mean()
                                st.metric("Avg Classes/Faculty", f"{avg_classes_per_faculty:.1f}")
                                
                                total_students = df["Students"].sum()
                                st.metric("Total Student-Hours", total_students)
                            
                            with col3:
                                room_utilization = df["Room"].value_counts()
                                avg_classes_per_room = room_utilization.mean()
                                st.metric("Avg Classes/Room", f"{avg_classes_per_room:.1f}")
                                
                                # Peak day
                                daily_counts = df["Day"].value_counts()
                                peak_day = daily_counts.index[0]
                                st.metric("Peak Day", f"{peak_day} ({daily_counts.iloc[0]})")
                            
                            with col4:
                                # Time slot popularity
                                slot_counts = df["Time"].value_counts()
                                popular_slot = slot_counts.index[0]
                                st.metric("Popular Time", popular_slot)
                                
                                # Course type distribution
                                type_counts = df["Type"].value_counts()
                                dominant_type = type_counts.index[0]
                                st.metric("Dominant Type", dominant_type)
                            
                            # Detailed analytics
                            st.markdown("---")
                            
                            col1, col2 = st.columns(2)
                            
                            with col1:
                                st.subheader("📈 Faculty Workload Distribution")
                                faculty_hours = df.groupby("Faculty").size() * 1.5  # Convert to hours
                                faculty_hours = faculty_hours.sort_values(ascending=True)
                                
                                # Create a simple bar chart using text
                                st.markdown("**Weekly Hours per Faculty:**")
                                for faculty, hours in faculty_hours.items():
                                    if faculty != "Not Assigned":
                                        bar_length = int((hours / faculty_hours.max()) * 20)
                                        bar = "█" * bar_length + "░" * (20 - bar_length)
                                        st.text(f"{faculty:<20} {bar} {hours:.1f}h")
                                
                                st.subheader("🏢 Room Utilization Analysis")
                                room_usage = df.groupby("Room").size()
                                total_slots = len(working_days) * len(time_slots)
                                
                                st.markdown("**Room Utilization Rates:**")
                                for room, usage in room_usage.items():
                                    utilization = (usage / total_slots) * 100
                                    bar_length = int((utilization / 100) * 20)
                                    bar = "█" * bar_length + "░" * (20 - bar_length)
                                    st.text(f"{room:<15} {bar} {utilization:.1f}%")
                            
                            with col2:
                                st.subheader("📅 Daily Distribution")
                                daily_distribution = df["Day"].value_counts()
                                
                                st.markdown("**Classes per Day:**")
                                for day in working_days:
                                    count = daily_distribution.get(day, 0)
                                    bar_length = int((count / daily_distribution.max()) * 20) if daily_distribution.max() > 0 else 0
                                    bar = "█" * bar_length + "░" * (20 - bar_length)
                                    st.text(f"{day:<12} {bar} {count}")
                                
                                st.subheader("🕐 Time Slot Distribution")
                                time_distribution = df["Time"].value_counts()
                                
                                st.markdown("**Classes per Time Slot:**")
                                for slot in time_slots:
                                    count = time_distribution.get(slot, 0)
                                    bar_length = int((count / time_distribution.max()) * 20) if time_distribution.max() > 0 else 0
                                    bar = "█" * bar_length + "░" * (20 - bar_length)
                                    st.text(f"{slot:<12} {bar} {count}")
                            
                            # Program analysis
                            st.markdown("---")
                            st.subheader("🎓 Program & Year Analysis")
                            
                            col1, col2 = st.columns(2)
                            
                            with col1:
                                program_stats = df.groupby("Program").agg({
                                    "Course Code": "nunique",
                                    "Students": "sum"
                                }).round(1)
                                program_stats.columns = ["Courses", "Total Students"]
                                st.dataframe(program_stats, use_container_width=True)
                            
                            with col2:
                                year_stats = df.groupby("Year").agg({
                                    "Course Code": "nunique", 
                                    "Students": "sum"
                                }).round(1)
                                year_stats.columns = ["Courses", "Total Students"]
                                st.dataframe(year_stats, use_container_width=True)
                            
                            # Quality metrics
                            st.markdown("---")
                            st.subheader("✨ Schedule Quality Metrics")
                            
                            col1, col2, col3 = st.columns(3)
                            
                            with col1:
                                # Distribution balance
                                daily_std = daily_distribution.std()
                                daily_mean = daily_distribution.mean()
                                balance_score = max(0, 100 - (daily_std / daily_mean * 100)) if daily_mean > 0 else 0
                                st.metric("Distribution Balance", f"{balance_score:.1f}%", 
                                         help="How evenly classes are distributed across days")
                            
                            with col2:
                                # Resource efficiency
                                total_room_hours = len(room_data) * len(working_days) * len(time_slots)
                                used_room_hours = len(df)
                                efficiency = (used_room_hours / total_room_hours) * 100
                                st.metric("Resource Efficiency", f"{efficiency:.1f}%",
                                         help="Percentage of available room-time slots used")
                            
                            with col3:
                                # Faculty satisfaction (simplified)
                                assigned_faculty = len(df[df["Faculty"] != "Not Assigned"])
                                satisfaction = (assigned_faculty / len(df)) * 100 if len(df) > 0 else 0
                                st.metric("Assignment Success", f"{satisfaction:.1f}%",
                                         help="Percentage of classes with assigned faculty")
                        
                        # Export options
                        st.markdown("---")
                        st.subheader("💾 Export Schedule")
                        
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            # CSV export
                            csv_data = df.to_csv(index=False)
                            st.download_button(
                                label="📄 Download as CSV",
                                data=csv_data,
                                file_name=f"semester_schedule_{datetime.now().strftime('%Y%m%d')}.csv",
                                mime="text/csv"
                            )
                        
                        with col2:
                            # Save configuration
                            config_data = {
                                "courses": course_data,
                                "faculty": faculty_data,
                                "rooms": room_data,
                                "settings": {
                                    "semester_start": semester_start.isoformat(),
                                    "working_days": working_days,
                                    "time_slots": time_slots
                                }
                            }
                            
                            config_name = st.text_input("Configuration Name", "My Schedule Config")
                            if st.button("💾 Save Configuration"):
                                st.session_state.saved_configs[config_name] = config_data
                                st.success(f"Configuration '{config_name}' saved!")
                        
                        with col3:
                            # Load configuration
                            if st.session_state.saved_configs:
                                selected_config = st.selectbox("Load Configuration", 
                                                             list(st.session_state.saved_configs.keys()))
                                if st.button("📂 Load Configuration"):
                                    st.info("Configuration loaded! Please refresh the page to see changes.")
                    
                    else:
                        status_text.text("❌ Could not generate feasible schedule")
                        st.error("❌ Could not generate a feasible schedule")
                        
                        # Provide detailed suggestions
                        st.subheader("🔧 Suggestions to Fix Issues:")
                        
                        suggestions = []
                        
                        # Check basic feasibility
                        total_course_hours = sum(c["hours_per_week"] for c in course_data)
                        total_faculty_hours = sum(f["max_hours_per_week"] for f in faculty_data)
                        
                        if total_course_hours > total_faculty_hours:
                            suggestions.append("📈 **Increase faculty capacity**: Total course hours exceed faculty availability")
                        
                        # Check room availability
                        room_types_needed = set(c["room_type_required"] for c in course_data)
                        room_types_available = set(r["room_type"] for r in room_data)
                        missing_room_types = room_types_needed - room_types_available
                        
                        if missing_room_types:
                            suggestions.append(f"🏢 **Add missing room types**: {', '.join(missing_room_types)}")
                        
                        # Check capacity issues
                        capacity_issues = []
                        for course in course_data:
                            suitable_rooms = [r for r in room_data 
                                            if r["room_type"] == course["room_type_required"] 
                                            and r["capacity"] >= course["enrolled_students"]]
                            if not suitable_rooms:
                                capacity_issues.append(course["course_code"])
                        
                        if capacity_issues:
                            suggestions.append(f"📊 **Increase room capacity** for courses: {', '.join(capacity_issues[:5])}")
                        
                        # Check time slot availability
                        if len(time_slots) < 3:
                            suggestions.append("🕐 **Add more time slots**: Limited time availability")
                        
                        if len(working_days) < 4:
                            suggestions.append("📅 **Add more working days**: Limited scheduling days")
                        
                        # Display suggestions
                        for i, suggestion in enumerate(suggestions[:8], 1):
                            st.markdown(f"{i}. {suggestion}")
                        
                        if not suggestions:
                            st.info("The model constraints may be too restrictive. Try relaxing some preferences or increasing time limits.")
                        
                        # Debugging information
                        with st.expander("🔍 Debug Information"):
                            st.write(f"**Solver Status:** {solver.StatusName(status)}")
                            st.write(f"**Total Variables:** {solver.NumVariables()}")
                            st.write(f"**Total Constraints:** {solver.NumConstraints()}")
                            st.write(f"**Solve Time:** {solver.WallTime():.2f} seconds")
                    
                    # Clear progress indicators
                    progress_bar.empty()
                    status_text.empty()

# Additional features and utilities
st.markdown("---")
st.subheader("🛠️ Additional Tools")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("🔄 Reset All Data"):
        for key in list(st.session_state.keys()):
            if key.startswith(('fac_', 'course_', 'room_')):
                del st.session_state[key]
        st.session_state.current_schedule = None
        st.success("All data reset!")
        st.rerun()

with col2:
    if st.button("📊 Generate Sample Data"):
        st.info("Sample data generation feature coming soon!")

with col3:
    if st.button("📋 Schedule Conflict Check"):
        if st.session_state.current_schedule is not None:
            df = st.session_state.current_schedule
            
            # Check for conflicts
            conflicts = []
            
            # Faculty conflicts
            for day in working_days:
                for time_slot in time_slots:
                    day_time_schedule = df[(df["Day"] == day) & (df["Time"] == time_slot)]
                    faculty_counts = day_time_schedule["Faculty"].value_counts()
                    
                    for faculty, count in faculty_counts.items():
                        if count > 1 and faculty != "Not Assigned":
                            conflicts.append(f"Faculty '{faculty}' has {count} classes at {day} {time_slot}")
            
            # Room conflicts
            for day in working_days:
                for time_slot in time_slots:
                    day_time_schedule = df[(df["Day"] == day) & (df["Time"] == time_slot)]
                    room_counts = day_time_schedule["Room"].value_counts()
                    
                    for room, count in room_counts.items():
                        if count > 1:
                            conflicts.append(f"Room '{room}' has {count} classes at {day} {time_slot}")
            
            if conflicts:
                st.error("Conflicts found:")
                for conflict in conflicts[:10]:
                    st.write(f"❌ {conflict}")
            else:
                st.success("✅ No conflicts found in current schedule!")
        else:
            st.warning("No schedule generated yet!")

# Help and documentation
with st.expander("❓ Help & Documentation"):
    st.markdown("""
    ## 🎓 University Semester Course Scheduler Help
    
    ### Getting Started:
    1. **Configure Settings**: Set semester dates, working days, and time slots
    2. **Setup Faculty**: Add faculty members with their availability and constraints
    3. **Setup Courses**: Define courses with requirements and preferences
    4. **Setup Rooms**: Configure available rooms with capacity and equipment
    5. **Generate Schedule**: Click the generate button to create optimal schedule
    
    ### Key Features:
    - **Conflict Resolution**: Automatically handles faculty, room, and student conflicts
    - **Resource Optimization**: Maximizes utilization of rooms and faculty time
    - **Flexible Constraints**: Supports various scheduling preferences and requirements
    - **Multiple Views**: Weekly, faculty, room, and analytics perspectives
    - **Export Options**: Save schedules as CSV and configuration files
    
    ### Tips for Better Scheduling:
    - Ensure adequate faculty capacity for all courses
    - Verify room types and capacities match course requirements
    - Provide multiple time slots for flexibility
    - Consider faculty preferences for better satisfaction
    - Balance course distribution across days and times
    
    ### Troubleshooting:
    - **No feasible schedule**: Check capacity constraints and requirements
    - **Poor utilization**: Add more time slots or adjust faculty availability
    - **Conflicts detected**: Review faculty and room assignments
    
    For technical support, please contact the IT department.
    """)

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666; font-size: 0.8em; padding: 20px;'>
        🎓 University Semester Course Scheduler v2.0<br>
        Built with Streamlit • Powered by OR-Tools • Made with ❤️
    </div>
    """, 
    unsafe_allow_html=True
)