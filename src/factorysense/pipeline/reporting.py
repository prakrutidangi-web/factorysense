from pyspark.sql import DataFrame
from pyspark.sql.functions import col, count, lit, round
from pyspark.sql.functions import sum as spark_sum


def build_quality_summary(validated_frame: DataFrame) -> DataFrame:
    total_records = validated_frame.count()

    return (
        validated_frame.agg(
            spark_sum("missing_required_field").alias("missing_required_field_count"),
            spark_sum("invalid_timestamp").alias("invalid_timestamp_count"),
            spark_sum("invalid_stage").alias("invalid_stage_count"),
            spark_sum("invalid_units").alias("invalid_units_count"),
            spark_sum("invalid_sensor_reading").alias("invalid_sensor_reading_count"),
            spark_sum("duplicate_record").alias("duplicate_record_count"),
            spark_sum("has_quality_issue").alias("total_problem_records"),
        )
        .withColumn("total_records", lit(total_records))
        .withColumn(
            "data_quality_score",
            round(
                ((lit(total_records) - col("total_problem_records")) / lit(total_records)) * 100,
                2,
            ),
        )
    )


def build_manufacturing_kpis(clean_frame: DataFrame) -> DataFrame:
    return (
        clean_frame.groupBy("plant_id", "product_type", "production_stage")
        .agg(
            count("*").alias("total_records"),
            spark_sum("units_produced").alias("total_units_produced"),
            spark_sum("defective_units").alias("total_defective_units"),
            round(
                (spark_sum("defective_units") / spark_sum("units_produced")) * 100,
                2,
            ).alias("defect_rate_percent"),
            round(
                spark_sum("energy_consumption_kwh") / spark_sum("units_produced"),
                4,
            ).alias("energy_per_unit"),
        )
        .orderBy("plant_id", "product_type", "production_stage")
    )
