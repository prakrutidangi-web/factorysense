from pyspark.sql import DataFrame
from pyspark.sql.functions import col, count, lit, when


def validate_schema(frame: DataFrame, required_columns: tuple[str, ...]) -> None:
    available_columns = set(frame.columns)
    missing_columns = sorted(set(required_columns) - available_columns)

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")


def add_quality_flags(frame: DataFrame, expected_stages: tuple[str, ...]) -> DataFrame:
    validated = (
        frame.withColumn(
            "missing_required_field",
            when(
                col("record_id").isNull()
                | col("batch_id").isNull()
                | col("plant_id").isNull()
                | col("machine_id").isNull()
                | col("product_type").isNull()
                | col("production_stage").isNull()
                | col("operator_id").isNull(),
                1,
            ).otherwise(0),
        )
        .withColumn(
            "invalid_timestamp",
            when(col("end_time") <= col("start_time"), 1).otherwise(0),
        )
        .withColumn(
            "invalid_stage",
            when(~col("production_stage").isin(*expected_stages), 1).otherwise(0),
        )
        .withColumn(
            "invalid_units",
            when(
                (col("units_produced") <= 0)
                | (col("defective_units") < 0)
                | (col("defective_units") > col("units_produced")),
                1,
            ).otherwise(0),
        )
        .withColumn(
            "invalid_sensor_reading",
            when(
                (col("temperature_c") < 0)
                | (col("temperature_c") > 120)
                | (col("pressure_bar") < 0)
                | (col("pressure_bar") > 20)
                | col("temperature_c").isNull()
                | col("pressure_bar").isNull(),
                1,
            ).otherwise(0),
        )
    )

    duplicate_keys = (
        validated.groupBy("record_id")
        .agg(count("*").alias("record_id_count"))
        .filter(col("record_id_count") > 1)
        .select("record_id")
        .withColumn("duplicate_record", lit(1))
    )

    validated = validated.join(duplicate_keys, on="record_id", how="left").fillna(
        {"duplicate_record": 0}
    )

    return validated.withColumn(
        "has_quality_issue",
        when(
            (col("missing_required_field") == 1)
            | (col("invalid_timestamp") == 1)
            | (col("invalid_stage") == 1)
            | (col("invalid_units") == 1)
            | (col("invalid_sensor_reading") == 1)
            | (col("duplicate_record") == 1),
            1,
        ).otherwise(0),
    )
