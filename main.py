from datetime import datetime, time, date

from pawpal_system import Owner, Pet, Task, Scheduler


def print_tasks(label: str, tasks) -> None:
    print(f"\n{label}")
    if not tasks:
        print("  (none)")
        return
    for task in tasks:
        preferred = task.preferred_time.strftime("%H:%M") if task.preferred_time else "Anytime"
        scheduled = task.scheduled_time.strftime("%H:%M") if task.scheduled_time else "Unscheduled"
        due = f", due {task.due_date}" if task.due_date else ""
        note = f" | {task.scheduling_note}" if task.scheduling_note else ""
        print(
            f"  [{task.status}] {task.pet_name}: {task.task_type}"
            f" (priority {task.priority}, {task.duration_minutes} min"
            f", preferred {preferred}, scheduled {scheduled}, {task.frequency}{due}){note}"
        )


def main():
    owner = Owner(name="Alex", contact_info="alex@example.com")
    owner.set_availability(["08:00-10:00", "17:00-20:00"])

    dog = Pet(name="Buddy", species="Dog", breed="Labrador", age=5)
    cat = Pet(name="Mittens", species="Cat", age=3)

    dog.add_task(Task(
        task_id="t1",
        pet_name="Buddy",
        task_type="Walk",
        duration_minutes=30,
        priority=9,
        preferred_time=time(9, 0),
        frequency="daily",
        due_date=date.today(),
    ))
    dog.add_task(Task(
        task_id="t2",
        pet_name="Buddy",
        task_type="Feed",
        duration_minutes=10,
        priority=10,
        preferred_time=time(8, 0),
        frequency="daily",
        due_date=date.today(),
    ))
    dog.add_task(Task(
        task_id="t3",
        pet_name="Buddy",
        task_type="Vet check",
        duration_minutes=45,
        priority=8,
        preferred_time=time(9, 15),
        frequency="once",
    ))
    cat.add_task(Task(
        task_id="t4",
        pet_name="Mittens",
        task_type="Medicine",
        duration_minutes=15,
        priority=7,
        preferred_time=time(9, 30),
        frequency="weekly",
        due_date=date.today(),
    ))
    cat.add_task(Task(
        task_id="t5",
        pet_name="Mittens",
        task_type="Playtime",
        duration_minutes=90,
        priority=4,
        preferred_time=time(19, 0),
        frequency="once",
    ))
    cat.add_task(Task(
        task_id="t6",
        pet_name="Mittens",
        task_type="Grooming",
        duration_minutes=80,
        priority=3,
        preferred_time=time(19, 10),
        frequency="once",
    ))

    owner.add_pet(dog)
    owner.add_pet(cat)

    scheduler = Scheduler(date=datetime.now())
    scheduler.generate_plan(owner)

    print(f"Availability: {', '.join(owner.available_time_slots)}")
    print_tasks("Auto-scheduled plan:", scheduler.assigned_tasks)

    print("\nScheduling notes:")
    issues = scheduler.get_schedule_issues()
    if issues:
        for issue in issues:
            print(f"  {issue}")
    else:
        print("  No reschedule suggestions needed.")

    print("\nConflict detection:")
    warnings = scheduler.get_conflict_warnings()
    if warnings:
        for warning in warnings:
            print(f"  {warning}")
    else:
        print("  No interval overlaps detected.")

    print("\n-- Marking t2 (Buddy: Feed, daily) as complete --")
    new_task = scheduler.mark_task_complete("t2", owner)
    if new_task:
        print(f"  Spawned next occurrence -> {new_task.task_id}: due {new_task.due_date}")

    scheduler.generate_plan(owner)
    print_tasks("Rebuilt plan after recurrence:", scheduler.assigned_tasks)
    print(f"\nPlan score: {scheduler.score_task_order():.2f}")
    print(f"Conflict flagged: {scheduler.conflict_check()}")


if __name__ == "__main__":
    main()
