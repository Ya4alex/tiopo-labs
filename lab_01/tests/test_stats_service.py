"""Unit-тесты StatsService: кэш-транзиции (лондонский вариант)."""

from services.stats import StatsService
from support import mothers as m


class TestSalaryStatsLondon:
    def test_cache_miss_calls_repo_and_stores(self, uow, cache):
        # Arrange
        cache.get_json.return_value = None
        uow.stats.salary_stats.return_value = m.stats_row()
        svc = StatsService(uow, cache)

        # Act
        out = svc.salary_stats()

        # Assert
        cache.get_json.assert_called_once_with("stats:salary:all:all")
        uow.stats.salary_stats.assert_called_once_with(None, None)
        assert out["cached"] is False
        assert out["avg_salary"] == 150000.0
        payload = cache.set_json.call_args.args[1]
        assert "cached" not in payload

    def test_cache_hit_skips_repo(self, uow, cache):
        # Arrange
        cache.get_json.return_value = {"vacancies_count": 5,
                                       "avg_salary": 1.0}
        svc = StatsService(uow, cache)

        # Act
        out = svc.salary_stats(city_id=1, skill_id=2)

        # Assert
        uow.stats.salary_stats.assert_not_called()
        cache.set_json.assert_not_called()
        assert out["cached"] is True and out["vacancies_count"] == 5

    def test_null_aggregates_stay_none(self, uow, cache):
        # Arrange: пустая выборка — avg/median=None
        uow.stats.salary_stats.return_value = m.stats_row(
            vacancies_count=0, avg_salary=None, min_salary=None,
            max_salary=None, median_salary=None)
        svc = StatsService(uow, cache)

        # Act
        out = svc.salary_stats()

        # Assert
        assert out["avg_salary"] is None and out["median_salary"] is None
        assert out["vacancies_count"] == 0

    def test_zero_ids_collapse_to_all_key(self, uow, cache):
        # Arrange: falsy city_id=0/skill_id=0 -> ключ 'all'
        uow.stats.salary_stats.return_value = m.stats_row()
        svc = StatsService(uow, cache)

        # Act
        svc.salary_stats(city_id=0, skill_id=0)

        # Assert
        cache.get_json.assert_called_once_with("stats:salary:all:all")
        uow.stats.salary_stats.assert_called_once_with(0, 0)
