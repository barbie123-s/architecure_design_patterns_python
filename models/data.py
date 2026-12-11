from dataclasses import asdict, dataclass

from models.enum import Period



@dataclass
class LogRequest:
    type: str
    minutes: int | float


@dataclass
class ActivityRequest:
    name: str
    calories_per_60_min: int | float


@dataclass
class PeriodRequest:
    period: str


@dataclass
class UserRequest:
    age: int | float
    gender: str
    weight_kg: int | float
    height_cm: int | float
    goal: str



@dataclass
class ActivityRecord:
    name: str
    calories_per_60_min: int | float


@dataclass
class LogRow:
    type: str
    minutes: int | float
    logged_at: str


@dataclass
class ActivityLogged:
    type: str
    minutes: int | float
    calories: int
    at: str
    event: str = "activity_logged"


@dataclass
class WeeklyGoalReached:
    calories: int
    goal: int
    at: str
    event: str = "weekly_goal_reached"


@dataclass
class UserRecord:
    age: int | float
    gender: str
    weight_kg: int | float
    height_cm: int | float
    goal: str



@dataclass
class LogResponse:
    type: str
    minutes: int | float
    calories: int
    logged_at: str
    weekly_calories: int
    weekly_goal: int
    goal_reached: bool


@dataclass
class ActivityResponse:
    name: str
    calories_per_60_min: int | float


@dataclass
class CaloriesLog:
    type: str
    minutes: int | float
    logged_at: str
    calories: int


@dataclass
class CaloriesResponse:
    period: str
    window_from: str
    to: str
    total_calories: int
    count: int
    logs: list[CaloriesLog]

    def to_dict(self):
        
        return {
            "period": self.period,
            "from": self.window_from,
            "to": self.to,
            "total_calories": self.total_calories,
            "count": self.count,
            "logs": [vars(log) for log in self.logs],
        }


@dataclass
class UserProfileResponse:
    age: int | float
    gender: str
    weight_kg: int | float
    height_cm: int | float
    goal: str


@dataclass
class TargetsResponse:
    period: str
    calories_burned: int
    weekly_calories: int
    activity_level: str
    activity: str
    daily_targets: dict | None
    bmr: float | None
    tdee: float | None


@dataclass
class RequestStatsResponse:
    count: int
    last_path: str | None
    last_seconds: float | None


@dataclass
class ErrorResponse:
    error: str


@dataclass
class MacrosQuery:
    age: int | float
    gender: str
    weight_kg: int | float
    height_cm: int | float
    activity: str
    goal: str


@dataclass
class MacrosResponse:
    activity: str
    daily_targets: dict
    bmr: int
    tdee: int