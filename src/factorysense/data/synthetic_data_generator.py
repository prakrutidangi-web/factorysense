import random
from datetime import timedelta
from pathlib import Path
from typing import Any

import pandas as pd
from faker import Faker

fake = Faker()

OUTPUT_PATH = Path("data/raw/manufacturing_operations.csv")
RECORD_COUNT = 100_000

PLANTS = ("Plant_A", "Plant_B", "Plant_C", "Plant_D")
MACHINES = tuple(f"MCH_{index:03d}" for index in range(1, 51))
PRODUCTS = ("Paint", "Adhesive", "Coating", "Resin", "Sealant")
STAGES = (
    "raw_material",
    "mixing",
    "assembly",
    "quality_check",
    "packaging",
    "dispatch",
)


def build_manufacturing_record(record_id: int) -> dict[str, Any]:
    start_time = fake.date_time_between(start_date="-90d", end_date="now")
    end_time = start_time + timedelta(minutes=random.randint(5, 240))

    return {
        "record_id": record_id,
        "batch_id": f"BATCH_{random.randint(1000, 9999)}",
        "plant_id": random.choice(PLANTS),
        "machine_id": random.choice(MACHINES),
        "product_type": random.choice(PRODUCTS),
        "production_stage": random.choice(STAGES),
        "operator_id": f"OP_{random.randint(100, 999)}",
        "start_time": start_time,
        "end_time": end_time,
        "units_produced": random.randint(50, 5_000),
        "defective_units": random.randint(0, 150),
        "temperature_c": round(random.uniform(18, 95), 2),
        "pressure_bar": round(random.uniform(1, 12), 2),
        "energy_consumption_kwh": round(random.uniform(10, 500), 2),
    }


def inject_quality_issues(frame: pd.DataFrame) -> pd.DataFrame:
    corrupted = frame.copy()

    for column in ("machine_id", "operator_id", "temperature_c"):
        sampled_index = corrupted.sample(frac=0.01, random_state=random.randint(1, 9999)).index
        corrupted.loc[sampled_index, column] = None

    duplicated_rows = corrupted.sample(frac=0.01, random_state=42)
    corrupted = pd.concat([corrupted, duplicated_rows], ignore_index=True)

    timestamp_issue_index = corrupted.sample(frac=0.01, random_state=24).index
    corrupted.loc[timestamp_issue_index, "end_time"] = corrupted.loc[
        timestamp_issue_index, "start_time"
    ] - pd.to_timedelta(60, unit="m")

    unit_issue_index = corrupted.sample(frac=0.005, random_state=99).index
    corrupted.loc[unit_issue_index, "defective_units"] = (
        corrupted.loc[unit_issue_index, "units_produced"] + 100
    )

    stage_issue_index = corrupted.sample(frac=0.005, random_state=123).index
    corrupted.loc[stage_issue_index, "production_stage"] = "unknown_stage"

    return corrupted


def generate_dataset(record_count: int = RECORD_COUNT) -> pd.DataFrame:
    records = [build_manufacturing_record(record_id) for record_id in range(1, record_count + 1)]
    frame = pd.DataFrame.from_records(records)
    return inject_quality_issues(frame)


def main() -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    dataset = generate_dataset()
    dataset.to_csv(OUTPUT_PATH, index=False)

    print(f"Generated manufacturing dataset: {OUTPUT_PATH}")
    print(f"Rows written: {len(dataset):,}")


if __name__ == "__main__":
    main()
