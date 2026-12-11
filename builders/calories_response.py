from factories.records import create_calories_log
from models.data import CaloriesResponse


class CaloriesResponseBuilder:
    def __init__(self):
        self.period = None
        self.window_from = None
        self.to = None
        self.total_calories = None
        self.count = None
        self.logs = []

    def set_window(self, period, start, end):
        self.period = period
        self.window_from = start.strftime("%Y-%m-%dT%H:%M:%S")
        self.to = end.strftime("%Y-%m-%dT%H:%M:%S")
        return self

    def add_totals(self, total_calories, count):
        self.total_calories = total_calories
        self.count = count
        return self

    def add_logs(self, logs):
        self.logs = list(logs)
        return self

    def get_result(self):
        return CaloriesResponse(
            period=self.period,
            window_from=self.window_from,
            to=self.to,
            total_calories=self.total_calories,
            count=self.count,
            logs=self.logs,
        )