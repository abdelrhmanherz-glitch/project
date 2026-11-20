from common import DomainError, required
from .models import GOAL_TYPES


class GoalService:
    def __init__(self, repository, measurements):
        self.repository = repository
        self.measurements = measurements

    def create(self, kind, name, target):
        goal_type = GOAL_TYPES.get(kind)
        if goal_type is None:
            raise DomainError("Geçerli bir hedef türü seçin.")
        goal = goal_type(target)
        return self.repository.add(kind, required(name, "Hedef adı"), goal.target)

    def archive(self, goal_id):
        if not self.repository.archive(goal_id):
            raise DomainError("Hedef bulunamadı.")

    def statuses(self, day, active_only=False):
        values_by_metric = {}
        for row in self.repository.list(active_only):
            goal = GOAL_TYPES[row["kind"]](row["target"])
            if goal.metric not in values_by_metric:
                values_by_metric[goal.metric] = self.measurements.values(goal.metric, day)
            values = values_by_metric[goal.metric]
            yield row, goal.progress(values), goal.reached(values)
