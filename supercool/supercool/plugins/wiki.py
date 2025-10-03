import wikipedia
from ..core.plugins import register


@register("wiki")
def wiki_plugin(params):
    """Wikipedia summary. Params: query, sentences=2, lang=en"""
    query = params.get("query")
    if not query:
        return "Provide query, e.g., -p query=Python"
    lang = params.get("lang", "en")
    sentences = int(params.get("sentences", 2))
    try:
        wikipedia.set_lang(lang)
        return wikipedia.summary(query, sentences=sentences)
    except Exception as exc:
        return f"wiki error: {exc}"

