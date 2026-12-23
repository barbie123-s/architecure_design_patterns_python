import json
import urllib.parse
import urllib.request
from dataclasses import asdict

from factories.records import create_macros_query
from models.enum import ActivityLevel

ACTIVITY_FOR_API = {
    ActivityLevel.NOT_ACTIVE: "sedentary",
    ActivityLevel.LITTLE_ACTIVITY: "lightly_active",
    ActivityLevel.MODERATE: "moderately_active",
    ActivityLevel.ACTIVE: "very_active",
    ActivityLevel.VERY_ACTIVE: "extra_active",
}


class MacrosServiceError(Exception):
    pass


class MacrosAdapter:
    URL = "https://calorieapiadmin.com/api/v1/public/calc/macros"
    USER_AGENT = "calorie-lab/1.0"

    def get_targets(self, user, level):
        api_activity = ACTIVITY_FOR_API[level]
        macros_query = create_macros_query(
            user.age,
            user.gender,
            user.weight_kg,
            user.height_cm,
            api_activity,
            user.goal,
        )
        url = self.URL + "?" + urllib.parse.urlencode(asdict(macros_query))
        print("calling", url)

        try:
            outgoing = urllib.request.Request(
                url, headers={"User-Agent": self.USER_AGENT}
            )
            remote = urllib.request.urlopen(outgoing, timeout=10)
            payload = json.loads(remote.read().decode())
            remote.close()
        except Exception as err:
            print("macros api failed", err)
            raise MacrosServiceError("could not load daily targets") from err

        return {
            "activity": api_activity,
            "daily_targets": payload.get("daily_targets"),
            "bmr": payload.get("bmr"),
            "tdee": payload.get("tdee"),
        }