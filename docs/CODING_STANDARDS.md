# Project Coding Standards

This document establishes the python programming guidelines, styles, patterns, and constraints used in this platform.

---

## 1. Python Environment & Execution
* **Target Version**: Python 3.10+
* All scripts must load dependencies and execute without warnings or import exceptions when triggered using standard system shell invocations.

---

## 2. Code Style & Standards
* **PEP8 Conformance**: Follow standard PEP8 naming conventions.
  * Class names: `CamelCase`
  * Function/variable names: `snake_case`
  * Global constants: `UPPER_SNAKE_CASE`
* **Type Hints**: Type annotations are **mandatory** on all public module function inputs, returns, and configuration parameters.
* **Docstrings**: Provide standard docstring explanations using Sphinx or Google format for classes and methods explaining:
  * Purpose of the module.
  * Expected argument types and description.
  * Raised exceptions and returned items.

---

## 3. Path Management
* **Pathlib Usage**: Do **NOT** use `os.path` operations. Always import and utilize `pathlib.Path` for:
  * Checking path existence (`.exists()`).
  * Creating missing nested directories (`.mkdir(parents=True, exist_ok=True)`).
  * Resolving absolute file anchors (`.resolve()`).
* **Absolute Path Bans**: Avoid hardcoding root system paths. Reference workspace locations dynamically using paths parsed relative to `Path(__file__)` or standard configuration folders.

---

## 4. Object Schemas & validation
* **Pydantic Validation**: Implement data model validation structures using Pydantic `BaseModel`.
* **Mutability**: Refrain from exposing mutable global variables. Settings parameters should be loaded into frozen schemas or accessed through static config getters.
