from app.config import Settings


def test_database_url_preserves_delimiters_and_hides_password_when_printed():
    sample = "example@value:/%+ #"
    config = Settings(
        _env_file=None,
        postgres_host="test-db",
        postgres_db="campusops_test",
        postgres_user="demo@example.org",
        postgres_password=sample,
        postgres_port=5432,
    )
    url = config.database_url
    assert url.drivername == "postgresql+psycopg"
    assert url.translate_connect_args() == {
        "host": "test-db",
        "port": 5432,
        "database": "campusops_test",
        "username": "demo@example.org",
        "password": sample,
    }
    assert sample not in str(url)
    assert sample not in repr(url)
