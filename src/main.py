from src.database import get_engine
from src.etl import extract, transform_and_validate, load
from src.logger import get_logger

logger = get_logger()

def run_pipeline():
    logger.info("========== LABORATORY ETL STARTED ==========")
    engine = get_engine()
    raw = extract()
    clean, rejected = transform_and_validate(raw)
    load(clean, engine)
    logger.info(
        "Pipeline finished. Input=%s Accepted=%s Rejected=%s",
        len(raw), len(clean), len(rejected)
    )
    print("\nPipeline summary")
    print("----------------")
    print(f"Input rows:    {len(raw)}")
    print(f"Accepted rows: {len(clean)}")
    print(f"Rejected rows: {len(rejected)}")
    print("Clean file:    data/processed/cleaned_laboratory_tests.csv")
    print("Rejected file: data/processed/rejected_laboratory_tests.csv")
    print("Log file:      logs/pipeline.log")

if __name__ == "__main__":
    run_pipeline()
