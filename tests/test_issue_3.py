from keepa.brief_params import brief_product_params

def test_brief_product_params_defaults():
    params = brief_product_params()
    assert params["history"] is False
    assert params["offers"] is None
    assert params["buybox"] is False
    assert params["update"] is None

def test_brief_product_params_override():
    params = brief_product_params(history=True, extra="val")
    assert params["history"] is True
    assert params["extra"] == "val"
    assert params["offers"] is None
