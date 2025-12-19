
def brief_product_params(**kwargs):
    """
    Return a dictionary of query parameters optimized for low token cost.

    This helper returns a configuration that disables expensive data retrievals
    like history, offers, buybox, and forcing updates. It's useful for checking
    current stats or basic product info without draining your token quota.

    Defaults applied (unless overridden):
    - history: False
    - offers: None (disabled)
    - buybox: False
    - update: None (no forced update)
    - stats: None (stats only if requested, but defaults to off in query generally)

    Parameters
    ----------
    **kwargs : dict
        Any additional parameters to include or override defaults.

    Returns
    -------
    dict
        A dictionary suitable for passing to api.query(**params).
    """
    defaults = {
        "history": False,
        "offers": None,
        "buybox": False,
        "update": None,
        "stats": None
    }
    defaults.update(kwargs)
    return defaults
