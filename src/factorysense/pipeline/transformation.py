from pyspark.sql import DataFrame
from pyspark.sql.functions import col


def build_clean_dataset(validated_frame: DataFrame) -> DataFrame:
    return validated_frame.filter(col("has_quality_issue") == 0)


def build_rejected_dataset(validated_frame: DataFrame) -> DataFrame:
    return validated_frame.filter(col("has_quality_issue") == 1)
