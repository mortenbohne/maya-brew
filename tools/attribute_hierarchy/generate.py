"""Generate attribute classes backed by handwritten plug behavior and extensions."""

# @not-generated

from pathlib import Path

from maya_brew.attributes._foundation import attribute_extensions as ae
from maya_brew.attributes._foundation.native_attribute_hierarchy import (
    AttributeFamily,
    AttributeType,
)

HEADER = "# AUTO-GENERATED; DO NOT EDIT.\n# @generated\n"


def _class_sources(
    name: str,
    parent: str,
    attribute_type: AttributeType,
    parent_class: type[ae.Attribute],
) -> tuple[str, str, type[ae.Attribute]]:
    bases = ae.get_bases(name, parent_class)
    wrapper = type(name, bases, {"_attribute_type": attribute_type})
    stub_bases = ", ".join(
        parent if base is parent_class else f"ae.{base.__name__}" for base in bases
    )
    return (
        f"\n\nclass {name}(*ae.get_bases({name!r}, {parent})):\n"
        f"    _attribute_type: ClassVar[AttributeType] = {attribute_type!r}\n",
        f"\n\nclass {name}({stub_bases}):\n"
        "    _attribute_type: ClassVar[AttributeType]\n",
        wrapper,
    )


def generate_attribute_files(
    families: dict[str, AttributeFamily],
    subtypes: dict[str, dict[int, tuple[str, ...]]],
) -> dict[str, str]:
    type_import = f"from {AttributeType.__module__} import AttributeType\n"
    extension_import = f"import {ae.__name__} as ae\n"
    runtime = [HEADER, "from typing import ClassVar\n", type_import, extension_import]
    stub = [HEADER, "from typing import ClassVar\n", type_import, extension_import]
    constants = [
        HEADER,
        type_import,
        "from . import classes\n\nTYPE_CLASSES = {\n",
    ]
    ordered_families = sorted(
        families.values(), key=lambda family: (len(family.inheritance), family.name)
    )
    wrappers: dict[str, type[ae.Attribute]] = {}
    for family in ordered_families:
        class_name = family.name.removeprefix("MFn")
        parent_name = family.parent
        if parent_name is None:
            parent = "ae.Attribute"
            parent_class = ae.Attribute
        else:
            parent = parent_name.removeprefix("MFn")
            parent_class = wrappers[parent_name]
        attribute_type = AttributeType(family.name)
        class_source, stub_source, wrapper = _class_sources(
            class_name, parent, attribute_type, parent_class
        )
        wrappers[family.name] = wrapper
        runtime.append(class_source)
        stub.append(stub_source)
        constants.append(f"    {attribute_type!r}: classes.{class_name},\n")

    for family, values in sorted(subtypes.items()):
        parent = family.removeprefix("MFn")
        prefix = parent.removesuffix("Attribute")
        for value, aliases in sorted(values.items()):
            names = [
                f"{prefix}{alias.removeprefix('k')}Attribute"
                for alias in sorted(aliases)
            ]
            class_name = names[0]
            attribute_type = AttributeType(family, value)
            class_source, stub_source, _ = _class_sources(
                class_name, parent, attribute_type, wrappers[family]
            )
            runtime.append(class_source)
            stub.append(stub_source)
            constants.append(f"    {attribute_type!r}: classes.{class_name},\n")
            for alias_name in names[1:]:
                alias_source = f"\n{alias_name} = {class_name}\n"
                runtime.append(alias_source)
                stub.append(alias_source)

    constants.append("}\n")
    return {
        "classes.py": "".join(runtime),
        "classes.pyi": "".join(stub),
        "constants.py": "".join(constants),
        "__init__.py": HEADER,
    }


def write_attribute_snapshot(
    families: dict[str, AttributeFamily],
    subtypes: dict[str, dict[int, tuple[str, ...]]],
    version: str,
    *,
    destination_root: Path,
) -> None:
    artifacts = generate_attribute_files(families, subtypes)
    destination = destination_root / f"maya_{version}"
    destination.mkdir(parents=True, exist_ok=True)
    for filename, content in artifacts.items():
        (destination / filename).write_text(content, encoding="utf-8", newline="\n")


