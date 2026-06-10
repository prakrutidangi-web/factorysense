import pytest
from factorysense.config import PipelineConfig
from factorysense.pipeline.validation import add_quality_flags
from pyspark.sql import SparkSession


@pytest.fixture(scope="session")
def spark() -> SparkSession:
    session = SparkSession.builder.appName("FactorySenseTests").master("local[*]").getOrCreate()
    yield session
    session.stop()


def test_invalid_units_are_flagged(spark: SparkSession) -> None:
    config = PipelineConfig()

    frame = spark.createDataFrame(
        [
            {
                "record_id": 1,
                "batch_id": "BATCH_1001",
                "plant_id": "Plant_A",
                "machine_id": "MCH_001",
                "product_type": "Paint",
                "production_stage": "mixing",
                "operator_id": "OP_101",
                "start_time": "2026-01-01 10:00:00",
                "end_time": "2026-01-01 11:00:00",
                "units_produced": 100,
                "defective_units": 150,
                "temperature_c": 40.0,
                "pressure_bar": 5.0,
                "energy_consumption_kwh": 100.0,
            }
        ]
    )

    validated = add_quality_flags(frame, config.expected_stages)
    row = validated.collect()[0]

    assert row["invalid_units"] == 1
    assert row["has_quality_issue"] == 1


def test_invalid_stage_is_flagged(spark: SparkSession) -> None:
    config = PipelineConfig()

    frame = spark.createDataFrame(
        [
            {
                "record_id": 1,
                "batch_id": "BATCH_1001",
                "plant_id": "Plant_A",
                "machine_id": "MCH_001",
                "product_type": "Paint",
                "production_stage": "wrong_stage",
                "operator_id": "OP_101",
                "start_time": "2026-01-01 10:00:00",
                "end_time": "2026-01-01 11:00:00",
                "units_produced": 100,
                "defective_units": 5,
                "temperature_c": 40.0,
                "pressure_bar": 5.0,
                "energy_consumption_kwh": 100.0,
            }
        ]
    )

    validated = add_quality_flags(frame, config.expected_stages)
    row = validated.collect()[0]

    assert row["invalid_stage"] == 1
    assert row["has_quality_issue"] == 1
