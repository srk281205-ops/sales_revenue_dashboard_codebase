import pandas as pd
import pytest
from app import prepare

def test_case_insensitive_columns_and_profit():
    df=pd.DataFrame({"ORDER DATE":["2025-01-01"],"Product Name":["A"],"Qty":[2],"Unit Price":[100],"Cost":[120]})
    out=prepare(df)
    assert out.iloc[0]["revenue"] == 200
    assert out.iloc[0]["profit"] == 80

def test_missing_required_columns():
    with pytest.raises(ValueError, match="Order Date"):
        prepare(pd.DataFrame({"Product":["A"],"Revenue":[20]}))

def test_revenue_input_without_unit_price():
    out=prepare(pd.DataFrame({"Order Date":["2025-02-01"],"Product":["A"],"Revenue":[500]}))
    assert out.iloc[0]["revenue"] == 500
