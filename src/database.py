
from sqlalchemy import text
from config import engine


def test_database():
    try:
        with engine.connect() as connection:
            result = connection.execute(
                text("SELECT COUNT(*) FROM lab_tests_etl")
            )
            count = result.scalar()

            print("Database connection successful!")
            print("Current records in lab_tests_etl:", count)

    except Exception as error:
        print("Database operation failed:", error)


if __name__ == "__main__":
    test_database()
