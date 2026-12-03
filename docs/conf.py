"""Sphinx configuration for surfit.

The documentation is kept as two parallel source trees, ``docs/en`` and
``docs/ru``, which share this file.  They are built into ``../<lang>/``, and
the theme's locale widget switches between the two roots;
``docs/check_docs.py`` fails the build when the two drift apart.

Build both languages with ``docs/build.sh``.
"""

import os
from types import MappingProxyType

_SURFIT = "surfit"
_LANG_EN = "en"
_LANG_RU = "ru"
_TEXT = "text"
_LINK = "link"

project = _SURFIT
author = "M. V. Dmitrievsky, V. N. Kutrunov"
copyright = "2002-2007 M. V. Dmitrievsky & V. N. Kutrunov"

extensions = ["sphinx_tabs.tabs"]

html_static_path = ["_static"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store", "README.md"]

root_doc = "index"

# One of the two trees is built per invocation: sphinx-build -D language=ru ...

version = "3.7"
release = "3.7.6"

try:
    import sphinx_nefertiti  # noqa: F401
except ImportError:  # the theme is optional, alabaster ships with Sphinx
    html_theme = "alabaster"
else:
    html_theme = "sphinx_nefertiti"

HEADER_LINKS = MappingProxyType({
    _LANG_EN: [
        {_TEXT: "First steps", _LINK: "first_steps"},
        {_TEXT: "Python", _LINK: "python"},
        {_TEXT: "Formats", _LINK: "formats"},
    ],
    _LANG_RU: [
        {_TEXT: "Первые шаги", _LINK: "first_steps"},
        {_TEXT: "Python", _LINK: "python"},
        {_TEXT: "Форматы", _LINK: "formats"},
    ],
})

html_theme_options = {
    "style": "green",
    "project_name_font": "Montserrat",
    "monospace_font": "Fira Code",
    "monospace_font_size": "1.0rem",
    "documentation_font_size": "1.1rem",
    "doc_headers_font": "Montserrat",
    "pygments_light_style": "pastie",
    "pygments_dark_style": "dracula",
    "logo": "logo.svg",
    "logo_width": 28,
    "logo_height": 28,
    "logo_alt": _SURFIT,
    "repository_url": "https://github.com/cfdbwrbq/surfit",
    "repository_name": _SURFIT,
    "current_version": release,
    "header_links": HEADER_LINKS[_LANG_EN],
    "locales": [
        (_LANG_EN, "/en/"),
        (_LANG_RU, "/ru/"),
    ],
}

html_css_files = ["custom.css"]
html_js_files = ["copy_code.js"]
html_title = _SURFIT
html_short_title = _SURFIT
html_show_sourcelink = False

def _localize_header_links(app, config):
    """The conf file is shared by both trees; the -D language comes later."""
    language = config.language or "en"
    options = dict(config.html_theme_options or {})
    options["header_links"] = HEADER_LINKS.get(language, HEADER_LINKS["en"])
    config.html_theme_options = options


def setup(app):
    app.connect("config-inited", _localize_header_links)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
