import streamlit as st
from datetime import datetime, time

from pawpal_system import Owner, Pet, Task, Scheduler

st.set_page_config(page_title="PawPal+", page_icon="P", layout="wide")

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;600;700;800&display=swap');

    :root {
        --bg: #f5efe4;
        --card: rgba(255, 252, 246, 0.88);
        --card-strong: #fffaf0;
        --ink: #1e1b18;
        --muted: #6f665e;
        --accent: #c86f31;
        --accent-dark: #8a4a20;
        --line: rgba(107, 85, 64, 0.16);
        --mint: #dff3e8;
        --rose: #f9e0d6;
    }

    html, body, [class*="css"]  {
        color-scheme: light !important;
    }

    .stApp {
        background:
            radial-gradient(circle at top left, rgba(249, 198, 129, 0.28), transparent 30%),
            radial-gradient(circle at top right, rgba(129, 190, 156, 0.24), transparent 28%),
            linear-gradient(180deg, #f8f2e7 0%, #f3ebdf 42%, #efe6da 100%);
        color: var(--ink);
        font-family: "Manrope", sans-serif;
    }

    .block-container {
        padding-top: 2.2rem;
        padding-bottom: 2rem;
        max-width: 1250px;
    }

    h1, h2, h3, label, [data-testid="stMetricLabel"] {
        font-family: "Manrope", sans-serif !important;
    }

    p, span, div, label {
        color: var(--ink);
    }

    [data-testid="stSidebar"] {
        background: rgba(255, 249, 240, 0.85);
        border-right: 1px solid var(--line);
    }

    [data-testid="stSidebar"] * {
        color: var(--ink) !important;
    }

    [data-testid="stHeader"] {
        background: rgba(245, 239, 228, 0.7) !important;
    }

    [data-testid="stForm"],
    [data-testid="stMetric"],
    div[data-testid="stAlert"],
    div[data-testid="stTable"] {
        border-radius: 22px;
    }

    [data-testid="stForm"] {
        background: var(--card);
        border: 1px solid var(--line);
        padding: 1rem 1rem 0.2rem 1rem;
        box-shadow: 0 16px 40px rgba(74, 55, 33, 0.08);
    }

    [data-testid="stMetric"] {
        background: var(--card);
        border: 1px solid var(--line);
        padding: 0.8rem;
        box-shadow: 0 10px 30px rgba(74, 55, 33, 0.06);
    }

    div[data-testid="stAlert"] {
        border: 1px solid var(--line);
        box-shadow: 0 10px 30px rgba(74, 55, 33, 0.05);
    }

    .hero {
        background:
            linear-gradient(135deg, rgba(255, 248, 236, 0.94), rgba(249, 229, 205, 0.95)),
            linear-gradient(120deg, rgba(200, 111, 49, 0.08), rgba(83, 145, 109, 0.1));
        border: 1px solid rgba(138, 74, 32, 0.12);
        border-radius: 28px;
        padding: 1.6rem 1.6rem 1.4rem 1.6rem;
        box-shadow: 0 18px 55px rgba(103, 72, 41, 0.12);
        margin-bottom: 1.2rem;
    }

    .hero-kicker {
        text-transform: uppercase;
        letter-spacing: 0.18em;
        color: var(--accent-dark);
        font-size: 0.75rem;
        font-weight: 800;
        margin-bottom: 0.6rem;
    }

    .hero-title {
        font-size: 2.7rem;
        line-height: 1.02;
        font-weight: 800;
        color: var(--ink);
        margin-bottom: 0.5rem;
    }

    .hero-copy {
        color: var(--muted);
        font-size: 1rem;
        max-width: 760px;
        margin-bottom: 0;
    }

    .panel {
        background: var(--card);
        border: 1px solid var(--line);
        border-radius: 24px;
        padding: 1.2rem 1.2rem 0.9rem 1.2rem;
        box-shadow: 0 16px 40px rgba(74, 55, 33, 0.08);
        margin-bottom: 1rem;
    }

    .panel h3 {
        margin: 0 0 0.4rem 0;
        font-size: 1.1rem;
    }

    .panel p {
        color: var(--muted);
        margin-bottom: 0;
    }

    .pill-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.55rem;
        margin-top: 0.8rem;
    }

    .pill {
        background: rgba(200, 111, 49, 0.1);
        color: var(--accent-dark);
        border: 1px solid rgba(200, 111, 49, 0.12);
        border-radius: 999px;
        padding: 0.42rem 0.8rem;
        font-size: 0.86rem;
        font-weight: 700;
    }

    .pet-card {
        background: linear-gradient(180deg, rgba(255, 251, 244, 0.92), rgba(250, 241, 231, 0.96));
        border: 1px solid var(--line);
        border-radius: 22px;
        padding: 1rem;
        margin-bottom: 0.7rem;
        box-shadow: 0 12px 24px rgba(74, 55, 33, 0.06);
    }

    .pet-name {
        font-weight: 800;
        font-size: 1rem;
        color: var(--ink);
    }

    .pet-meta {
        color: var(--muted);
        font-size: 0.92rem;
        margin-top: 0.25rem;
    }

    .section-title {
        font-size: 1.15rem;
        font-weight: 800;
        margin-bottom: 0.25rem;
        color: var(--ink);
    }

    .section-copy {
        color: var(--muted);
        margin-bottom: 0.9rem;
    }

    .schedule-shell {
        background: rgba(255, 252, 246, 0.92);
        border: 1px solid var(--line);
        border-radius: 28px;
        padding: 1.2rem;
        box-shadow: 0 16px 40px rgba(74, 55, 33, 0.08);
    }

    .tiny-note {
        color: var(--muted);
        font-size: 0.88rem;
        margin-top: -0.25rem;
    }

    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div,
    .stTextInput > div > div,
    .stNumberInput > div > div,
    .stTimeInput > div > div {
        background: rgba(255, 252, 246, 0.96) !important;
        color: var(--ink) !important;
        border: 1px solid rgba(138, 74, 32, 0.18) !important;
        border-radius: 16px !important;
    }

    div[data-baseweb="select"] *,
    div[data-baseweb="input"] *,
    .stTextInput input,
    .stNumberInput input,
    .stTimeInput input,
    textarea {
        color: var(--ink) !important;
        -webkit-text-fill-color: var(--ink) !important;
        caret-color: var(--ink) !important;
        background: transparent !important;
        opacity: 1 !important;
    }

    input[type="number"],
    input[type="time"],
    input[inputmode="numeric"] {
        color: var(--ink) !important;
        -webkit-text-fill-color: var(--ink) !important;
        background: transparent !important;
        opacity: 1 !important;
        caret-color: var(--ink) !important;
    }

    .stNumberInput button,
    .stTimeInput button {
        color: var(--ink) !important;
        background: transparent !important;
    }

    input::placeholder,
    textarea::placeholder {
        color: var(--muted) !important;
        opacity: 1 !important;
    }

    [data-testid="stRadio"] label,
    [data-testid="stCheckbox"] label,
    [data-testid="stSelectbox"] label,
    [data-testid="stTextInput"] label,
    [data-testid="stNumberInput"] label,
    [data-testid="stTimeInput"] label {
        color: var(--ink) !important;
        font-weight: 700 !important;
    }

    [data-testid="stRadio"] [role="radiogroup"] label {
        background: rgba(255, 250, 242, 0.9);
        border: 1px solid rgba(138, 74, 32, 0.15);
        border-radius: 999px;
        padding: 0.3rem 0.8rem;
    }

    [data-testid="stDataFrame"] {
        background: rgba(255, 252, 246, 0.94);
        border: 1px solid var(--line);
        border-radius: 22px;
        overflow: hidden;
    }

    [data-testid="stDataFrame"] * {
        color: var(--ink) !important;
    }

    [data-testid="stTable"] * {
        color: var(--ink) !important;
    }

    [data-testid="stMetricValue"],
    [data-testid="stMetricDelta"],
    [data-testid="stCaptionContainer"],
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li {
        color: var(--ink) !important;
    }

    [data-baseweb="popover"],
    [data-baseweb="menu"],
    [role="listbox"] {
        background: #fffaf2 !important;
        color: var(--ink) !important;
        border: 1px solid rgba(138, 74, 32, 0.16) !important;
        box-shadow: 0 14px 32px rgba(74, 55, 33, 0.14) !important;
    }

    [data-baseweb="popover"] *,
    [data-baseweb="menu"] *,
    [role="listbox"] * {
        color: var(--ink) !important;
        background: transparent !important;
    }

    [role="option"] {
        background: #fffaf2 !important;
        color: var(--ink) !important;
    }

    [role="option"]:hover,
    [role="option"][aria-selected="true"] {
        background: #f3e3cf !important;
        color: var(--ink) !important;
    }

    .stCheckbox, .stRadio, .stSelectbox, .stTextInput, .stNumberInput, .stTimeInput {
        background: transparent !important;
    }

    .quick-guide {
        background: linear-gradient(180deg, rgba(255, 252, 246, 0.96), rgba(248, 238, 224, 0.96));
        border: 1px solid var(--line);
        border-radius: 22px;
        padding: 1rem 1rem 0.8rem 1rem;
        margin-bottom: 1rem;
        box-shadow: 0 12px 28px rgba(74, 55, 33, 0.08);
    }

    .quick-guide h4 {
        margin: 0 0 0.55rem 0;
        font-size: 1rem;
        color: var(--ink);
    }

    .quick-guide ol {
        margin: 0;
        padding-left: 1.1rem;
        color: var(--ink);
    }

    .quick-guide li {
        margin-bottom: 0.3rem;
        color: var(--ink);
    }

    [data-testid="stMarkdownContainer"] code {
        background: rgba(200, 111, 49, 0.1);
        color: var(--accent-dark) !important;
        border-radius: 8px;
        padding: 0.12rem 0.35rem;
    }

    .stButton > button, .stFormSubmitButton > button {
        background: linear-gradient(135deg, #c86f31, #a25222);
        color: white;
        border: none;
        border-radius: 999px;
        font-weight: 800;
        padding: 0.62rem 1.1rem;
        box-shadow: 0 10px 24px rgba(160, 84, 35, 0.25);
    }

    .stButton > button:hover, .stFormSubmitButton > button:hover {
        background: linear-gradient(135deg, #b8622a, #8f471d);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def render_pet_cards(pets: list[Pet]) -> None:
    if not pets:
        st.info("No pets yet. Add one to start building the care plan.")
        return

    for pet in pets:
        breed = pet.breed or "Mixed"
        age = f"{pet.age} years old" if pet.age is not None else "Age unknown"
        st.markdown(
            f"""
            <div class="pet-card">
                <div class="pet-name">{pet.name}</div>
                <div class="pet-meta">{pet.species.title()} • {breed} • {age}</div>
                <div class="pet-meta">{len(pet.tasks)} tracked tasks</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# Everything lives in session state so data survives Streamlit reruns.
if "owner" not in st.session_state:
    st.session_state.owner = None
if "task_counter" not in st.session_state:
    st.session_state.task_counter = 0
if "scheduler" not in st.session_state:
    st.session_state.scheduler = None
if "recur_notice" not in st.session_state:
    st.session_state.recur_notice = None

st.markdown(
    """
    <div class="hero">
        <div class="hero-kicker">Pet Care Planner</div>
        <div class="hero-title">PawPal+ Smart Daily Care Studio</div>
        <p class="hero-copy">
            Build a realistic day plan for multiple pets, auto-place tasks into available time windows,
            and showcase why the scheduler made each decision.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.sidebar.markdown("## PawPal+")
st.sidebar.caption("A polished Streamlit demo for pet care scheduling.")
st.sidebar.markdown(
    """
    <div class="quick-guide">
        <h4>Quick Start</h4>
        <ol>
            <li>Save the owner profile and availability windows.</li>
            <li>Add pets, then add care tasks for each pet.</li>
            <li>Generate the smart schedule to auto-place tasks.</li>
            <li>Review scheduling notes and mark tasks done.</li>
        </ol>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="panel">
        <h3>Owner Setup</h3>
        <p>Start with owner details and real availability windows so the scheduler has enough context to build a feasible day.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

col_a, col_b, col_c = st.columns([1.2, 1.2, 1])
with col_a:
    owner_name = st.text_input("Your name", value="Jordan")
with col_b:
    owner_contact = st.text_input("Contact (email / phone)", value="jordan@example.com")
with col_c:
    availability_text = st.text_input(
        "Availability windows",
        value="08:00-10:00, 17:00-20:00",
        help="Comma separated HH:MM-HH:MM ranges.",
    )

if st.button("Save owner profile", use_container_width=False):
    owner = Owner(name=owner_name, contact_info=owner_contact)
    slots = [slot.strip() for slot in availability_text.split(",") if slot.strip()]
    owner.set_availability(slots)
    st.session_state.owner = owner
    st.session_state.scheduler = None
    st.success(f"Owner profile saved for **{owner_name}**.")

if st.session_state.owner is None:
    st.info("Save the owner profile above to unlock the pet and schedule workspace.")
    st.stop()

owner: Owner = st.session_state.owner

all_tasks = owner.get_all_tasks()
scheduled_tasks = [task for task in all_tasks if task.scheduled_time is not None]

metric_a, metric_b, metric_c, metric_d = st.columns(4)
metric_a.metric("Pets", len(owner.pets))
metric_b.metric("Tasks", len(all_tasks))
metric_c.metric("Scheduled", len(scheduled_tasks))
metric_d.metric("Availability", len(owner.available_time_slots))

st.markdown(
    f"""
    <div class="pill-row">
        <div class="pill">Owner: {owner.name}</div>
        <div class="pill">Contact: {owner.contact_info}</div>
        <div class="pill">Windows: {", ".join(owner.available_time_slots) if owner.available_time_slots else "All day"}</div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.caption("Tip: give important tasks a preferred time and higher priority so the auto-scheduler treats them first.")

left_col, right_col = st.columns([1.05, 1], gap="large")

with left_col:
    st.markdown('<div class="section-title">Pet Profiles</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-copy">Keep the roster visible so the app reads like a real care dashboard instead of a plain form stack.</div>',
        unsafe_allow_html=True,
    )

    with st.form("add_pet_form", clear_on_submit=True):
        pet_col1, pet_col2, pet_col3 = st.columns(3)
        with pet_col1:
            pet_name = st.text_input("Pet name", value="Mochi")
        with pet_col2:
            species = st.selectbox("Species", ["dog", "cat", "other"])
        with pet_col3:
            breed = st.text_input("Breed")
        age = st.number_input("Age (years)", min_value=0, max_value=30, value=3)
        submitted_pet = st.form_submit_button("Add pet", use_container_width=True)

    if submitted_pet:
        owner.add_pet(Pet(name=pet_name, species=species, breed=breed or None, age=int(age)))
        st.success(f"Added **{pet_name}** to the household.")

    render_pet_cards(owner.pets)

with right_col:
    st.markdown('<div class="section-title">Care Task Builder</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-copy">Create high-priority tasks with optional preferred times and let the scheduler place them intelligently.</div>',
        unsafe_allow_html=True,
    )

    if not owner.pets:
        st.info("Add a pet first so tasks can be assigned.")
    else:
        with st.form("add_task_form", clear_on_submit=True):
            target_pet_name = st.selectbox("Pet", [pet.name for pet in owner.pets])
            task_col1, task_col2 = st.columns(2)
            with task_col1:
                task_type = st.text_input("Task type", value="Morning walk")
                duration = st.number_input("Duration (min)", min_value=1, max_value=240, value=20)
            with task_col2:
                priority = st.slider("Priority", 1, 10, 5)
                frequency = st.selectbox("Recurrence", ["once", "daily", "weekly"])

            use_time = st.checkbox("Give this task a preferred start time")
            preferred_time = st.time_input("Preferred time", value=time(9, 0)) if use_time else None
            submitted_task = st.form_submit_button("Add care task", use_container_width=True)

        if submitted_task:
            st.session_state.task_counter += 1
            new_task = Task(
                task_id=f"t{st.session_state.task_counter}",
                pet_name=target_pet_name,
                task_type=task_type,
                duration_minutes=int(duration),
                priority=priority,
                frequency=frequency,
                preferred_time=preferred_time,
            )
            for pet in owner.pets:
                if pet.name == target_pet_name:
                    pet.add_task(new_task)
                    break
            st.session_state.scheduler = None
            st.success(f"Added **{task_type}** for {target_pet_name}.")

        if all_tasks:
            st.markdown('<div class="tiny-note">Task inventory updates instantly as you build the plan.</div>', unsafe_allow_html=True)
            st.dataframe(
                [
                    {
                        "Pet": task.pet_name,
                        "Task": task.task_type,
                        "Min": task.duration_minutes,
                        "Priority": task.priority,
                        "Recurrence": task.frequency,
                        "Preferred": task.preferred_time.strftime("%H:%M") if task.preferred_time else "-",
                        "Scheduled": task.scheduled_time.strftime("%H:%M") if task.scheduled_time else "-",
                        "Status": task.status,
                        "Reason": task.scheduling_note or "Not scheduled yet",
                    }
                    for task in all_tasks
                ],
                use_container_width=True,
                hide_index=True,
            )

st.markdown("---")
st.markdown(
    """
    <div class="schedule-shell">
        <div class="section-title">Daily Schedule Studio</div>
        <div class="section-copy">Generate the daily plan, inspect scheduling tradeoffs, and mark completed tasks without leaving the dashboard.</div>
    """,
    unsafe_allow_html=True,
)

toolbar_left, toolbar_mid, toolbar_right = st.columns([1, 1, 1.4])
with toolbar_left:
    generate_schedule = st.button("Generate smart schedule", use_container_width=True)
with toolbar_mid:
    sort_mode = st.radio("Sort by", ["Priority", "Time"], horizontal=True)
with toolbar_right:
    filter_col1, filter_col2 = st.columns(2)
    with filter_col1:
        pet_options = ["All"] + [pet.name for pet in owner.pets]
        filter_pet = st.selectbox("Filter pet", pet_options)
    with filter_col2:
        filter_status = st.selectbox("Filter status", ["All", "pending", "done"])

if generate_schedule:
    if not owner.get_all_tasks():
        st.warning("Add at least one task before generating a schedule.")
    else:
        sched = Scheduler(date=datetime.now())
        sched.generate_plan(owner)
        st.session_state.scheduler = sched
        st.session_state.recur_notice = None

if st.session_state.recur_notice:
    st.info(st.session_state.recur_notice)

sched: Scheduler = st.session_state.scheduler

if sched is None:
    st.info("Generate the smart schedule to see automatic placement, reschedule suggestions, and completion controls.")
else:
    summary_col1, summary_col2 = st.columns([1.1, 1.6])
    with summary_col1:
        if sched.get_conflict_warnings():
            for warning in sched.get_conflict_warnings():
                st.warning(warning.replace("WARNING: ", ""))
        else:
            st.success(sched.plan_description)
        st.metric("Average priority score", f"{sched.score_task_order():.1f} / 10")

    with summary_col2:
        issues = sched.get_schedule_issues()
        if issues:
            st.markdown("**Scheduling notes**")
            for issue in issues:
                st.info(issue)
        else:
            st.markdown("**Scheduling notes**")
            st.success("All tasks fit cleanly into the current schedule windows.")

    pet_arg = None if filter_pet == "All" else filter_pet
    status_arg = None if filter_status == "All" else filter_status
    tasks_to_show = (
        sched.filter_tasks(pet_name=pet_arg, status=status_arg)
        if (pet_arg or status_arg)
        else list(sched.assigned_tasks)
    )
    if sort_mode == "Time":
        tasks_to_show = sorted(tasks_to_show, key=lambda task: task.scheduled_time or time(23, 59))

    if not tasks_to_show:
        st.info("No tasks match the current filters.")
    else:
        schedule_rows = []
        for index, task in enumerate(tasks_to_show, 1):
            schedule_rows.append(
                {
                    "#": index,
                    "Pet": task.pet_name,
                    "Task": task.task_type,
                    "Duration": f"{task.duration_minutes} min",
                    "Priority": task.priority,
                    "Preferred": task.preferred_time.strftime("%H:%M") if task.preferred_time else "Anytime",
                    "Scheduled": task.scheduled_time.strftime("%H:%M") if task.scheduled_time else "Unscheduled",
                    "Recurrence": task.frequency,
                    "Status": task.status,
                    "Reason": task.scheduling_note or "Not scheduled yet",
                }
            )
        st.dataframe(schedule_rows, use_container_width=True, hide_index=True)

    st.markdown("### Complete a Task")
    pending = [task for task in sched.assigned_tasks if task.status == "pending"]
    if not pending:
        st.success("All tasks are done for today.")
    else:
        complete_col1, complete_col2 = st.columns([2.2, 1])
        with complete_col1:
            task_labels = {f"{task.task_id} - {task.task_type} ({task.pet_name})": task.task_id for task in pending}
            chosen_label = st.selectbox("Select task to complete", list(task_labels.keys()))
        with complete_col2:
            st.markdown("<div style='height: 1.8rem;'></div>", unsafe_allow_html=True)
            mark_done = st.button("Mark task done", use_container_width=True)
        if mark_done:
            chosen_id = task_labels[chosen_label]
            new_task = sched.mark_task_complete(chosen_id, owner)
            sched.generate_plan(owner)
            if new_task:
                due = f" due {new_task.due_date}" if new_task.due_date else ""
                st.session_state.recur_notice = (
                    f"Recurring task spawned: **{new_task.task_type}** "
                    f"for {new_task.pet_name}{due} ({new_task.frequency})"
                )
            st.rerun()

st.markdown("</div>", unsafe_allow_html=True)
