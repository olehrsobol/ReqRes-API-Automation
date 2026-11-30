import json

from pathlib import Path
from functools import lru_cache
from jsonschema import Draft202012Validator
from referencing import Registry, Resource


SCHEMAS_DIR = Path(__file__).resolve().parent.parent / "schemas"


@lru_cache(maxsize=None)
def load_schema(schema_name: str) -> dict:
    with open(SCHEMAS_DIR / schema_name, encoding="utf-8") as schema_file:
        return json.load(schema_file)


@lru_cache(maxsize=1)
def build_registry() -> Registry:
    registry = Registry()
    for schema_path in sorted(SCHEMAS_DIR.glob("*.json")):
        schema = load_schema(schema_path.name)
        registry = registry.with_resource(
            schema["$id"], Resource.from_contents(schema)
        )
    return registry


def validate_schema(response_data, schema_name: str) -> None:
    validator = Draft202012Validator(
        load_schema(schema_name),
        registry=build_registry(),
        format_checker=Draft202012Validator.FORMAT_CHECKER,
    )
    errors = sorted(validator.iter_errors(response_data), key=lambda e: e.json_path)

    if errors:
        details = "\n".join(f"{e.json_path}: {e.message}" for e in errors)
        raise AssertionError(
            f"JSON Schema validation failed ({schema_name}):\n{details}"
        )