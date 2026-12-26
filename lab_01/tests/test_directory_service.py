import pytest

from services.directories import DirectoryService
from support import mothers as m


class TestListCitiesLondon:
    def test_list_cities_delegates(self, uow):
        # Arrange
        uow.directories.list_cities.return_value = [m.city_row()]
        svc = DirectoryService(uow)

        # Act
        out = svc.list_cities("мос", 10)

        # Assert
        uow.directories.list_cities.assert_called_once_with("мос", 10)
        assert out == [m.city_row()]

    def test_list_cities_repo_error_propagates(self, uow):
        # Arrange
        uow.directories.list_cities.side_effect = RuntimeError("db down")
        svc = DirectoryService(uow)

        # Act / Assert
        with pytest.raises(RuntimeError):
            svc.list_cities()


class TestListSkillsLondon:
    def test_list_skills_delegates(self, uow):
        # Arrange
        uow.directories.list_skills.return_value = [m.skill_row()]
        svc = DirectoryService(uow)

        # Act
        out = svc.list_skills("py", 5)

        # Assert
        uow.directories.list_skills.assert_called_once_with("py", 5)
        assert out == [m.skill_row()]

    def test_list_skills_repo_error_propagates(self, uow):
        # Arrange
        uow.directories.list_skills.side_effect = RuntimeError("db down")
        svc = DirectoryService(uow)

        # Act / Assert
        with pytest.raises(RuntimeError):
            svc.list_skills()
