from ..core.plugins import register


@register("calc")
def calc_plugin(params):
    """Simple calculator. Params: expr="1+2*3""" 
    expr = params.get("expr", "")
    if not expr:
        return "Provide expr, e.g., -p expr=1+2*3"
    # Very limited safe eval using Python eval with restricted globals
    allowed_names = {k: __builtins__[k] for k in ("abs", "round") if k in __builtins__}
    try:
        result = eval(expr, {"__builtins__": allowed_names}, {})
    except Exception as exc:
        return f"calc error: {exc}"
    return result

