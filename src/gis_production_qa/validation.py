from pathlib import Path

class ParameterValidationError(ValueError):
    pass

def require(value, name, tool):
    if value is None or (isinstance(value, str) and not value.strip()):
        raise ParameterValidationError(f"{tool}: '{name}' is required.")
    return value

def validate_layer_specs(specs, tool):
    if specs is None:
        return []
    if not isinstance(specs, (list, tuple)):
        raise ParameterValidationError(f"{tool}: 'support_layers' must be a list of dictionaries.")
    out = []
    for i, spec in enumerate(specs, 1):
        if not isinstance(spec, dict):
            raise ParameterValidationError(f"{tool}: support layer #{i} must be a dictionary.")
        if "input" not in spec or "output_name" not in spec:
            raise ParameterValidationError(
                f"{tool}: support layer #{i} requires 'input' and 'output_name'."
            )
        out.append(dict(spec))
    return out

def validate_field_mapping(mapping, name, tool):
    if not isinstance(mapping, dict) or not mapping:
        raise ParameterValidationError(f"{tool}: '{name}' must be a non-empty dictionary.")
    return dict(mapping)
