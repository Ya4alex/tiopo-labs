class StatsService:
    def __init__(self, uow, cache):
        self._uow = uow
        self._cache = cache

    def salary_stats(self, city_id=None, skill_id=None):
        key = f"stats:salary:{city_id or 'all'}:{skill_id or 'all'}"
        cached = self._cache.get_json(key)
        if cached is not None:
            return {**cached, "cached": True}

        row = self._uow.stats.salary_stats(city_id, skill_id)
        payload = {
            "vacancies_count": row["vacancies_count"],
            "avg_salary": float(row["avg_salary"]) if row["avg_salary"] is not None else None,
            "min_salary": row["min_salary"],
            "max_salary": row["max_salary"],
            "median_salary": float(row["median_salary"]) if row["median_salary"] is not None else None,
        }
        self._cache.set_json(key, payload)
        return {**payload, "cached": False}
