import json
from datetime import datetime, timedelta

from adapters.macros import MacrosAdapter, MacrosServiceError
from factories.records import (
    burned_calories,
    create_activity_records,
    create_log_records,
    create_targets_response,
    create_user_records,
)
from models.const import LIFESTYLE_ACTIVITY, MIN_CAL_PER_WEEK
from models.enum import ActivityLevel, Gender, Period


class TargetsError(Exception):
    def __init__(self, message, status):
        super().__init__(message)
        self.status = status


def read_json(path):
    file = open(path, "r")
    data = json.loads(file.read())
    file.close()
    return data


class TargetsFacade:
    def __init__(self, adapter=None):
        self.adapter = adapter or MacrosAdapter()

    def daily_targets(self, period):
        start, now = self._window(period)
        user = self._read_user()
        total = self._burned_calories(start, now)
        weekly_calories = self._weekly_calories(period, total)
        level = self._choose_level(weekly_calories, user.gender)

        try:
            remote = self.adapter.get_targets(user, level)
        except MacrosServiceError as err:
            raise TargetsError(str(err), 502) from err

        return create_targets_response(
            period,
            total,
            weekly_calories,
            level.value.replace("_", " "),
            remote["activity"],
            remote["daily_targets"],
            remote["bmr"],
            remote["tdee"],
        )

    def _window(self, period):
        now = datetime.now()
        if period == Period.DAY:
            return now - timedelta(days=1), now
        if period == Period.WEEK:
            return now - timedelta(days=7), now
        if period == Period.MONTH:
            return now - timedelta(days=30), now
        raise TargetsError("period must be day, week or month", 400)

    def _read_user(self):
        try:
            user_row = read_json("data/user.json")
        except Exception as err:
            print("could not read user", err)
            raise TargetsError("user is not saved", 400) from err

        for key in ("age", "gender", "weight_kg", "height_cm", "goal"):
            if key not in user_row:
                raise TargetsError("saved user is missing details", 400)

        user = create_user_records(user_row)[0]
        if user.gender not in [item.value for item in Gender]:
            raise TargetsError("saved user gender is not supported", 400)
        return user

    def _burned_calories(self, start, now):
        try:
            log_records = create_log_records(read_json("data/logs.json"))
        except Exception as err:
            print("could not read logs", err)
            log_records = []

        activity_records = create_activity_records(read_json("data/activities.json"))

        total = 0
        for item in log_records:
            when = datetime.strptime(item.logged_at, "%Y-%m-%dT%H:%M:%S")
            if when < start or when > now:
                continue

            per_hour = None
            for row in activity_records:
                if row.name == item.type:
                    per_hour = row.calories_per_60_min
                    break

            if per_hour is None:
                print("skipping unknown activity", item.type)
                continue

            total = total + burned_calories(per_hour, float(item.minutes))
        return total

    def _weekly_calories(self, period, total):
        if period == Period.DAY:
            return total * 7
        if period == Period.WEEK:
            return total
        return int(round(total * 7 / 30))

    def _choose_level(self, weekly_calories, gender):
        level = ActivityLevel.NOT_ACTIVE
        for name in ActivityLevel:
            band = LIFESTYLE_ACTIVITY[name][gender]
            if weekly_calories >= band[MIN_CAL_PER_WEEK]:
                level = name
        return level