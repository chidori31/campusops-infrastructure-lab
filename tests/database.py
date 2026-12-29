def require_test_database(environment: str, database: str | None) -> None:
    if environment != "testing" or database != "campusops_test":
        raise RuntimeError(
            "CampusOps tests require APP_ENV=testing and the campusops_test database"
        )
