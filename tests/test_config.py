from food_safety_intel.config import get_project_root, get_settings


def test_project_root_exists():
    assert get_project_root().exists()


def test_default_dataset_id():
    settings = get_settings()
    assert settings.dataset_id == "4ijn-s7e5"
