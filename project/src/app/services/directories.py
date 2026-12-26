class DirectoryService:
    def __init__(self, uow):
        self._uow = uow

    def list_cities(self, query=None, limit=100):
        return self._uow.directories.list_cities(query, limit)

    def list_skills(self, query=None, limit=100):
        return self._uow.directories.list_skills(query, limit)
