from datetime import datetime, time, date, timedelta

from pawpal_system import Task, Pet, Owner, Scheduler


def make_owner(slots=None) -> Owner:
    owner = Owner(name="Alex", contact_info="alex@example.com")
    owner.set_availability(slots or ["08:00-10:00", "17:00-20:00"])
    owner.add_pet(Pet(name="Buddy", species="Dog"))
    return owner


def add_task(owner: Owner, **kwargs) -> Task:
    task = Task(**kwargs)
    owner.pets[0].add_task(task)
    return task


def test_mark_done_changes_status():
    task = Task(task_id="t1", pet_name="Buddy", task_type="walk", duration_minutes=30, priority=1)
    assert task.status == "pending"
    task.mark_done()
    assert task.status == "done"


def test_add_task_increases_pet_task_count():
    pet = Pet(name="Buddy", species="Dog")
    assert len(pet.tasks) == 0
    task = Task(task_id="t1", pet_name="Buddy", task_type="walk", duration_minutes=30, priority=1)
    pet.add_task(task)
    assert len(pet.tasks) == 1


def test_generate_plan_keeps_preferred_time_when_slot_is_free():
    owner = make_owner(["09:00-11:00"])
    task = add_task(
        owner,
        task_id="t1",
        pet_name="Buddy",
        task_type="Walk",
        duration_minutes=30,
        priority=5,
        preferred_time=time(9, 0),
    )

    scheduler = Scheduler(date=datetime.now())
    scheduler.generate_plan(owner)

    assert task.scheduled_time == time(9, 0)
    assert task.scheduling_note == "Scheduled at preferred time."


def test_generate_plan_moves_task_when_preferred_time_is_blocked():
    owner = make_owner(["09:00-10:30"])
    high_priority = add_task(
        owner,
        task_id="t1",
        pet_name="Buddy",
        task_type="Medicine",
        duration_minutes=45,
        priority=10,
        preferred_time=time(9, 0),
    )
    lower_priority = add_task(
        owner,
        task_id="t2",
        pet_name="Buddy",
        task_type="Walk",
        duration_minutes=30,
        priority=5,
        preferred_time=time(9, 0),
    )

    scheduler = Scheduler(date=datetime.now())
    scheduler.generate_plan(owner)

    assert high_priority.scheduled_time == time(9, 0)
    assert lower_priority.scheduled_time == time(9, 45)
    assert "Moved from preferred time 09:00 to 09:45" in lower_priority.scheduling_note
    assert scheduler.get_schedule_issues() == [
        "Suggestion: move Buddy's Walk from 09:00 to 09:45."
    ]


def test_generate_plan_marks_task_unscheduled_when_no_slot_fits():
    owner = make_owner(["09:00-09:30"])
    task = add_task(
        owner,
        task_id="t1",
        pet_name="Buddy",
        task_type="Grooming",
        duration_minutes=45,
        priority=5,
        preferred_time=time(9, 0),
    )

    scheduler = Scheduler(date=datetime.now())
    scheduler.generate_plan(owner)

    assert task.scheduled_time is None
    assert "Unscheduled" in task.scheduling_note
    assert scheduler.get_schedule_issues() == [
        "No available slot for Buddy's Grooming within owner availability."
    ]


def test_generate_plan_respects_priority_for_best_slot():
    owner = make_owner(["09:00-10:00"])
    high_priority = add_task(
        owner,
        task_id="t1",
        pet_name="Buddy",
        task_type="Feed",
        duration_minutes=30,
        priority=10,
        preferred_time=time(9, 0),
    )
    low_priority = add_task(
        owner,
        task_id="t2",
        pet_name="Buddy",
        task_type="Playtime",
        duration_minutes=30,
        priority=2,
        preferred_time=time(9, 0),
    )

    scheduler = Scheduler(date=datetime.now())
    scheduler.generate_plan(owner)

    assert high_priority.scheduled_time == time(9, 0)
    assert low_priority.scheduled_time == time(9, 30)


def test_conflict_detection_uses_true_interval_overlap():
    scheduler = Scheduler(date=datetime.now())
    first = Task(
        task_id="t1",
        pet_name="Buddy",
        task_type="Vet check",
        duration_minutes=45,
        priority=9,
        scheduled_time=time(9, 0),
    )
    second = Task(
        task_id="t2",
        pet_name="Mittens",
        task_type="Medicine",
        duration_minutes=15,
        priority=8,
        scheduled_time=time(9, 30),
    )
    scheduler.assigned_tasks = [first, second]

    warnings = scheduler.get_conflict_warnings()

    assert scheduler.conflict_check() is True
    assert len(warnings) == 1
    assert "09:00-09:45" in warnings[0]
    assert "09:30-09:45" in warnings[0]


def test_recurring_task_completion_spawns_and_reschedules_next_occurrence():
    owner = make_owner(["08:00-09:00", "17:00-18:00"])
    recurring = add_task(
        owner,
        task_id="t1",
        pet_name="Buddy",
        task_type="Feed",
        duration_minutes=15,
        priority=10,
        preferred_time=time(8, 0),
        frequency="daily",
        due_date=date.today(),
    )

    scheduler = Scheduler(date=datetime.now())
    scheduler.generate_plan(owner)
    new_task = scheduler.mark_task_complete("t1", owner)
    scheduler.generate_plan(owner)

    assert recurring.status == "done"
    assert new_task is not None
    assert new_task.frequency == "daily"
    assert new_task.due_date == date.today() + timedelta(days=1)
    assert new_task.scheduled_time == time(8, 0)
    assert new_task.scheduling_note == "Scheduled at preferred time."
