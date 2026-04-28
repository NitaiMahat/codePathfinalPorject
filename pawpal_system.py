from dataclasses import dataclass, field
from datetime import datetime, time, date, timedelta
from typing import List, Optional, Dict, Tuple


@dataclass
class Task:
    task_id: str
    pet_name: str
    task_type: str
    duration_minutes: int
    priority: int
    preferred_time: Optional[time] = None
    scheduled_time: Optional[time] = None
    status: str = "pending"
    frequency: str = "once"          # "once" | "daily" | "weekly"
    due_date: Optional[date] = None  # the calendar date this task is due
    scheduling_note: Optional[str] = None

    def mark_done(self) -> None:
        """Mark this task as completed by setting its status to 'done'."""
        self.status = "done"

    def next_occurrence(self, counter: int) -> Optional["Task"]:
        """Return a new Task for the next occurrence if this task is recurring, else None.

        Uses timedelta to advance due_date by 1 day (daily) or 7 days (weekly).
        The caller is responsible for adding the returned task to the appropriate pet.
        """
        if self.frequency == "once":
            return None
        delta = timedelta(days=1 if self.frequency == "daily" else 7)
        next_due = (self.due_date + delta) if self.due_date else (date.today() + delta)
        return Task(
            task_id=f"{self.task_id}_r{counter}",
            pet_name=self.pet_name,
            task_type=self.task_type,
            duration_minutes=self.duration_minutes,
            priority=self.priority,
            preferred_time=self.preferred_time,
            scheduled_time=None,
            status="pending",
            frequency=self.frequency,
            due_date=next_due,
            scheduling_note=None,
        )

    def reschedule(self, new_time: time) -> None:
        """Update the preferred time for this task."""
        self.preferred_time = new_time

    def update_details(self, **kwargs) -> None:
        """Update any task field by keyword argument if the attribute exists."""
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)


@dataclass
class Pet:
    name: str
    species: str
    breed: Optional[str] = None
    age: Optional[int] = None
    health_notes: Optional[str] = None
    care_requirements: Dict[str, str] = field(default_factory=dict)
    tasks: List[Task] = field(default_factory=list)

    def update_health_notes(self, notes: str) -> None:
        """Replace the pet's health notes with new text."""
        self.health_notes = notes

    def describe(self) -> str:
        """Return a human-readable summary string for this pet."""
        return f"{self.name} ({self.species}, breed={self.breed}, age={self.age})"

    def needs_task(self, task_type: str) -> bool:
        """Return True if the pet has an incomplete task of the given type."""
        return any(task.task_type == task_type and task.status != "done" for task in self.tasks)

    def add_task(self, task: Task) -> None:
        """Append a Task to this pet's task list."""
        self.tasks.append(task)


@dataclass
class Owner:
    name: str
    contact_info: str
    preferences: Dict[str, str] = field(default_factory=dict)
    available_time_slots: List[str] = field(default_factory=list)
    pets: List[Pet] = field(default_factory=list)

    def update_preferences(self, new_preferences: Dict[str, str]) -> None:
        """Merge new key-value pairs into the owner's preferences."""
        self.preferences.update(new_preferences)

    def set_availability(self, slots: List[str]) -> None:
        """Replace the owner's available time slots with the provided list."""
        self.available_time_slots = slots

    def add_pet(self, pet: Pet) -> None:
        """Add a Pet to this owner's pet list."""
        self.pets.append(pet)

    def get_summary(self) -> Dict[str, str]:
        """Return a dictionary summarising the owner's pets, preferences, and availability."""
        return {
            "owner": self.name,
            "pets": ", ".join([pet.name for pet in self.pets]),
            "preferences": str(self.preferences),
            "availability": ", ".join(self.available_time_slots),
        }

    def get_all_tasks(self) -> List[Task]:
        """Collect and return every task across all of the owner's pets."""
        tasks = []
        for pet in self.pets:
            tasks.extend(pet.tasks)
        return tasks


class Scheduler:
    def __init__(self, date: datetime):
        self.date = date
        self.assigned_tasks: List[Task] = []
        self.constraints: Dict[str, str] = {}
        self.plan_description: Optional[str] = None
        self._recur_counter: int = 0  # used to generate unique IDs for recurring tasks
        self.schedule_issues: List[str] = []

    def generate_plan(self, owner: Owner) -> List[Task]:
        """Build and return a feasible daily task plan for the owner's pending tasks."""
        tasks = [task for task in owner.get_all_tasks() if task.status != "done"]
        tasks.sort(key=lambda t: (-t.priority, t.preferred_time or time(23, 59), t.task_id))

        availability = self._parse_availability(owner.available_time_slots)
        self.schedule_issues = []
        scheduled_tasks: List[Task] = []

        for task in tasks:
            task.scheduled_time = None
            task.scheduling_note = None

            if task.preferred_time and self._can_place(task, task.preferred_time, availability, scheduled_tasks):
                task.scheduled_time = task.preferred_time
                task.scheduling_note = "Scheduled at preferred time."
                scheduled_tasks.append(task)
                continue

            fallback_time = self._find_best_slot(task, availability, scheduled_tasks)
            if fallback_time is not None:
                task.scheduled_time = fallback_time
                if task.preferred_time is None:
                    task.scheduling_note = f"Scheduled in next available slot at {fallback_time.strftime('%H:%M')}."
                else:
                    task.scheduling_note = (
                        f"Moved from preferred time {task.preferred_time.strftime('%H:%M')} "
                        f"to {fallback_time.strftime('%H:%M')} due to a conflict or availability limit."
                    )
                    self.schedule_issues.append(
                        f"Suggestion: move {task.pet_name}'s {task.task_type} "
                        f"from {task.preferred_time.strftime('%H:%M')} to {fallback_time.strftime('%H:%M')}."
                    )
                scheduled_tasks.append(task)
                continue

            if task.preferred_time is None:
                task.scheduling_note = "Unscheduled: no available slot within owner availability."
            else:
                task.scheduling_note = (
                    f"Unscheduled: no available slot near preferred time {task.preferred_time.strftime('%H:%M')} "
                    "within owner availability."
                )
            self.schedule_issues.append(
                f"No available slot for {task.pet_name}'s {task.task_type} within owner availability."
            )

        self.assigned_tasks = tasks
        scheduled_count = sum(1 for task in tasks if task.scheduled_time is not None)
        self.plan_description = (
            f"Generated plan for {self.date.date()} with {scheduled_count} scheduled "
            f"of {len(tasks)} pending tasks."
        )
        return self.assigned_tasks

    # ── Step 2: Sorting ───────────────────────────────────────────────────────

    def sort_by_time(self) -> List[Task]:
        """Return assigned tasks sorted ascending by scheduled_time.

        Tasks without a scheduled_time are placed at the end (treated as 23:59).
        Uses sorted() with a lambda key so the original list order is preserved
        as a stable tiebreaker.
        """
        return sorted(
            self.assigned_tasks,
            key=lambda t: t.scheduled_time or time(23, 59),
        )

    # ── Step 2: Filtering ─────────────────────────────────────────────────────

    def filter_tasks(
        self,
        pet_name: Optional[str] = None,
        status: Optional[str] = None,
    ) -> List[Task]:
        """Return a filtered subset of assigned tasks.

        Pass pet_name to keep only that pet's tasks.
        Pass status (e.g. 'pending', 'done') to keep only tasks in that state.
        Both filters can be combined; omitting a parameter skips that filter.
        """
        result = self.assigned_tasks
        if pet_name is not None:
            result = [t for t in result if t.pet_name == pet_name]
        if status is not None:
            result = [t for t in result if t.status == status]
        return result

    # ── Step 3: Recurring task completion ────────────────────────────────────

    def mark_task_complete(self, task_id: str, owner: Owner) -> Optional[Task]:
        """Mark a task done and, if it is recurring, spawn the next occurrence.

        Finds the task by ID in assigned_tasks, calls mark_done(), then calls
        next_occurrence() to build the follow-up task.  The new task is added
        to the matching pet via pet.add_task() so it persists in the owner's
        data for the next generate_plan() call.

        Returns the newly created Task if one was spawned, otherwise None.
        """
        target = next((t for t in self.assigned_tasks if t.task_id == task_id), None)
        if target is None:
            return None

        target.mark_done()
        self._recur_counter += 1
        new_task = target.next_occurrence(self._recur_counter)

        if new_task is not None:
            for pet in owner.pets:
                if pet.name == target.pet_name:
                    pet.add_task(new_task)
                    break

        return new_task

    def score_task_order(self) -> float:
        """Return the average priority score of the current assigned task list."""
        if not self.assigned_tasks:
            return 0.0
        total_priority = sum(task.priority for task in self.assigned_tasks)
        return total_priority / len(self.assigned_tasks)

    def conflict_check(self) -> bool:
        """Return True if any two assigned tasks overlap in time."""
        return bool(self._find_conflicts(self.assigned_tasks))

    def get_conflict_warnings(self) -> List[str]:
        """Return a warning string for every interval overlap in the current plan."""
        warnings: List[str] = []
        for first, second in self._find_conflicts(self.assigned_tasks):
            first_end = self._add_minutes(first.scheduled_time, first.duration_minutes)
            second_end = self._add_minutes(second.scheduled_time, second.duration_minutes)
            warnings.append(
                "WARNING: overlap between "
                f"{first.pet_name}:{first.task_type} ({first.scheduled_time.strftime('%H:%M')}-{first_end.strftime('%H:%M')}) "
                f"and {second.pet_name}:{second.task_type} ({second.scheduled_time.strftime('%H:%M')}-{second_end.strftime('%H:%M')})"
            )
        return warnings

    def get_schedule_issues(self) -> List[str]:
        """Return human-readable scheduling suggestions and unscheduled notices."""
        return self.schedule_issues

    def get_todays_tasks(self) -> List[Task]:
        """Return the list of tasks assigned for today's schedule."""
        return self.assigned_tasks

    @staticmethod
    def _parse_availability(slots: List[str]) -> List[Tuple[time, time]]:
        """Parse owner availability windows like '08:00-10:00'."""
        if not slots:
            return [(time(0, 0), time(23, 59))]

        parsed: List[Tuple[time, time]] = []
        for raw_slot in slots:
            if not raw_slot:
                continue
            if "-" not in raw_slot:
                continue
            start_str, end_str = [part.strip() for part in raw_slot.split("-", maxsplit=1)]
            try:
                start = datetime.strptime(start_str, "%H:%M").time()
                end = datetime.strptime(end_str, "%H:%M").time()
            except ValueError:
                continue
            if start < end:
                parsed.append((start, end))
        parsed.sort(key=lambda slot: slot[0])
        return parsed or [(time(0, 0), time(23, 59))]

    @staticmethod
    def _time_to_minutes(value: time) -> int:
        return value.hour * 60 + value.minute

    @classmethod
    def _add_minutes(cls, value: time, minutes: int) -> time:
        total = (cls._time_to_minutes(value) + minutes) % (24 * 60)
        return time(total // 60, total % 60)

    @classmethod
    def _intervals_overlap(cls, start_a: time, duration_a: int, start_b: time, duration_b: int) -> bool:
        end_a = cls._time_to_minutes(start_a) + duration_a
        end_b = cls._time_to_minutes(start_b) + duration_b
        return cls._time_to_minutes(start_a) < end_b and cls._time_to_minutes(start_b) < end_a

    @classmethod
    def _fits_in_availability(cls, start: time, duration_minutes: int, availability: List[Tuple[time, time]]) -> bool:
        start_minutes = cls._time_to_minutes(start)
        end_minutes = start_minutes + duration_minutes
        return any(
            cls._time_to_minutes(window_start) <= start_minutes
            and end_minutes <= cls._time_to_minutes(window_end)
            for window_start, window_end in availability
        )

    @classmethod
    def _can_place(
        cls,
        task: Task,
        candidate_start: time,
        availability: List[Tuple[time, time]],
        scheduled_tasks: List[Task],
    ) -> bool:
        if not cls._fits_in_availability(candidate_start, task.duration_minutes, availability):
            return False
        for existing in scheduled_tasks:
            if existing.scheduled_time is None:
                continue
            if cls._intervals_overlap(
                candidate_start,
                task.duration_minutes,
                existing.scheduled_time,
                existing.duration_minutes,
            ):
                return False
        return True

    @classmethod
    def _get_free_gaps(
        cls,
        availability: List[Tuple[time, time]],
        scheduled_tasks: List[Task],
    ) -> List[Tuple[int, int]]:
        gaps: List[Tuple[int, int]] = []
        scheduled_intervals = sorted(
            (
                (cls._time_to_minutes(task.scheduled_time), cls._time_to_minutes(task.scheduled_time) + task.duration_minutes)
                for task in scheduled_tasks
                if task.scheduled_time is not None
            ),
            key=lambda interval: interval[0],
        )

        for window_start, window_end in availability:
            cursor = cls._time_to_minutes(window_start)
            window_end_minutes = cls._time_to_minutes(window_end)
            for interval_start, interval_end in scheduled_intervals:
                if interval_end <= cursor or interval_start >= window_end_minutes:
                    continue
                if cursor < interval_start:
                    gaps.append((cursor, interval_start))
                cursor = max(cursor, interval_end)
            if cursor < window_end_minutes:
                gaps.append((cursor, window_end_minutes))
        return gaps

    @classmethod
    def _find_best_slot(
        cls,
        task: Task,
        availability: List[Tuple[time, time]],
        scheduled_tasks: List[Task],
    ) -> Optional[time]:
        duration = task.duration_minutes
        gaps = cls._get_free_gaps(availability, scheduled_tasks)
        if task.preferred_time is None:
            for gap_start, gap_end in gaps:
                if gap_end - gap_start >= duration:
                    return time(gap_start // 60, gap_start % 60)
            return None

        preferred_minutes = cls._time_to_minutes(task.preferred_time)
        candidates: List[Tuple[int, int]] = []
        for gap_start, gap_end in gaps:
            latest_start = gap_end - duration
            if latest_start < gap_start:
                continue
            candidate = min(max(preferred_minutes, gap_start), latest_start)
            candidates.append((abs(candidate - preferred_minutes), candidate))

        if not candidates:
            return None

        _, best_start = min(candidates, key=lambda item: (item[0], item[1]))
        return time(best_start // 60, best_start % 60)

    @classmethod
    def _find_conflicts(cls, tasks: List[Task]) -> List[Tuple[Task, Task]]:
        conflicts: List[Tuple[Task, Task]] = []
        scheduled = [task for task in tasks if task.scheduled_time is not None]
        for index, first in enumerate(scheduled):
            for second in scheduled[index + 1:]:
                if cls._intervals_overlap(
                    first.scheduled_time,
                    first.duration_minutes,
                    second.scheduled_time,
                    second.duration_minutes,
                ):
                    conflicts.append((first, second))
        return conflicts
