from typing import Any, Type
from pydantic import BaseModel, ValidationError as PydanticValidationError
from exceptions import ValidationError

class ResponseValidator:
    """Validates python dictionary contents against specific Pydantic model definitions."""

    def validate(self, data: Any, response_model: Type[BaseModel]) -> BaseModel:
        """Validates python dataset properties mapping to a Pydantic Model.

        Args:
            data: Parsed dictionary or list.
            response_model: Pydantic schema model class.

        Returns:
            BaseModel: Populated Pydantic model instance.

        Raises:
            ValidationError: If model attributes do not match constraints.
        """
        try:
            if isinstance(data, dict):
                return response_model.model_validate(data)
            elif isinstance(data, str):
                return response_model.model_validate_json(data)
            else:
                return response_model.model_validate(data)
        except PydanticValidationError as e:
            raise ValidationError(f"Validation failed against schema {response_model.__name__}: {e}") from e
        except Exception as e:
            raise ValidationError(f"Unexpected error during model validation schema mapping: {e}") from e
