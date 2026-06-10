import argparse
import logging

from factorysense.config import PipelineConfig
from factorysense.logging_config import configure_logging
from factorysense.pipeline.ingestion import read_manufacturing_data
from factorysense.pipeline.reporting import build_manufacturing_kpis, build_quality_summary
from factorysense.pipeline.transformation import build_clean_dataset
from factorysense.pipeline.validation import add_quality_flags, validate_schema
from factorysense.spark.session import build_spark_session

logger = logging.getLogger(__name__)


def run_pipeline() -> None:
    configure_logging()
    config = PipelineConfig()

    spark = build_spark_session()

    try:
        logger.info("Reading raw manufacturing data from %s", config.raw_data_path)
        raw_frame = read_manufacturing_data(spark, config.raw_data_path)

        logger.info("Validating source schema")
        validate_schema(raw_frame, config.required_columns)

        logger.info("Applying manufacturing data quality rules")
        validated_frame = add_quality_flags(raw_frame, config.expected_stages)

        logger.info("Building clean manufacturing dataset")
        clean_frame = build_clean_dataset(validated_frame)

        logger.info("Building data quality summary")
        quality_summary = build_quality_summary(validated_frame)

        logger.info("Building manufacturing KPI report")
        manufacturing_kpis = build_manufacturing_kpis(clean_frame)

        logger.info("Writing validated dataset to %s", config.validated_data_path)
        validated_frame.write.mode("overwrite").parquet(str(config.validated_data_path))

        logger.info("Writing clean dataset to %s", config.clean_data_path)
        clean_frame.write.mode("overwrite").parquet(str(config.clean_data_path))

        logger.info("Writing quality summary to %s", config.quality_summary_path)
        quality_summary.coalesce(1).write.mode("overwrite").option("header", True).csv(
            str(config.quality_summary_path)
        )

        logger.info("Writing KPI report to %s", config.kpi_report_path)
        manufacturing_kpis.coalesce(1).write.mode("overwrite").option("header", True).csv(
            str(config.kpi_report_path)
        )

        logger.info("Pipeline completed successfully")

        quality_summary.show(truncate=False)
        manufacturing_kpis.show(20, truncate=False)

    finally:
        spark.stop()


def main() -> None:
    parser = argparse.ArgumentParser(description="FactorySense manufacturing data pipeline")
    parser.add_argument("command", choices=["run"], help="Pipeline command to execute")
    args = parser.parse_args()

    if args.command == "run":
        run_pipeline()


if __name__ == "__main__":
    main()
