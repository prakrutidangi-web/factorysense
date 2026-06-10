from factorysense.config import PipelineConfig


def test_required_columns_are_configured() -> None:
    config = PipelineConfig()

    assert "record_id" in config.required_columns
    assert "production_stage" in config.required_columns
    assert "units_produced" in config.required_columns


def test_expected_stages_are_configured() -> None:
    config = PipelineConfig()

    assert "quality_check" in config.expected_stages
    assert "dispatch" in config.expected_stages
