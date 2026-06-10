from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PipelineConfig:
    raw_data_path: Path = Path("data/raw/manufacturing_operations.csv")
    clean_data_path: Path = Path("data/processed/clean_manufacturing_data")
    validated_data_path: Path = Path("data/processed/validated_manufacturing_data")
    quality_summary_path: Path = Path("data/reports/data_quality_summary")
    kpi_report_path: Path = Path("data/reports/manufacturing_kpis")

    expected_stages: tuple[str, ...] = (
        "raw_material",
        "mixing",
        "assembly",
        "quality_check",
        "packaging",
        "dispatch",
    )

    required_columns: tuple[str, ...] = (
        "record_id",
        "batch_id",
        "plant_id",
        "machine_id",
        "product_type",
        "production_stage",
        "operator_id",
        "start_time",
        "end_time",
        "units_produced",
        "defective_units",
        "temperature_c",
        "pressure_bar",
        "energy_consumption_kwh",
    )
