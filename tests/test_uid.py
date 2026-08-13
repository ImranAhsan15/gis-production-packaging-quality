import pandas as pd
import pytest
from gis_production_qa.uid import compare_uid_frames
from gis_production_qa.validation import ParameterValidationError, validate_layer_specs

def test_uid_comparison():
    a = pd.DataFrame({"EA_UID":["A","B","B"],"ZONE":["1","1","1"]})
    b = pd.DataFrame({"EA_UID":["A","C"],"ZONE":["1","1"]})
    r = compare_uid_frames(a,b,"EA_UID")
    assert r["duplicate_uid_a"] == ["B"]
    assert r["missing_in_b"] == ["B"]
    assert r["missing_in_a"] == ["C"]

def test_field_mismatch():
    a = pd.DataFrame({"EA_UID":["A"],"ZONE":["1"]})
    b = pd.DataFrame({"EA_UID":["A"],"ZONE":["2"]})
    r = compare_uid_frames(a,b,"EA_UID",compare_fields=["ZONE"])
    assert len(r["field_mismatches"]) == 1

def test_layer_specs():
    assert validate_layer_specs([{"input":"a","output_name":"b"}],"T")[0]["output_name"]=="b"
    with pytest.raises(ParameterValidationError):
        validate_layer_specs([{"input":"a"}],"T")
