from pathlib import Path

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql.functions import col, to_timestamp


def read_manufacturing_data(spark: SparkSession, source_path: Path) -> DataFrame:
    frame = spark.read.option("header", True).option("inferSchema", True).csv(str(source_path))

    return frame.withColumn("start_time", to_timestamp(col("start_time"))).withColumn(
        "end_time", to_timestamp(col("end_time"))
    )
