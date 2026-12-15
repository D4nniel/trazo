"""Conservative heuristics for text leaving the studio. Never echo matches."""
import re
import unicodedata
from urllib.parse import unquote

MARKERS = re.compile(
    r"(?i)(?:-----BEGIN [\w ]*PRIVATE KEY|(?:bearer|basic)\s+\S+|"
    r"(?:(?:access|refresh|auth|api|private|client|session|secret|openai)?[ _.-]*)"
    r"(?:key|clave|token|password|passwd|contraseña|secreto?|cookie|authorization|pwd|api[\s_-]?key)"
    r"\b[^\w]{0,5}(?:=|:|\bes\b|\bis\b)\s*\S+|"
    r"(?:AKIA|ASIA)[A-Z0-9]{16}|AIza[A-Za-z0-9_-]{20,}|"
    r"(?:github_pat_|gh[pousr]_|sk[-_]|glpat-|xox[baprs]-)[a-zA-Z0-9_-]{5,}|"
    r"eyJ[a-zA-Z0-9_-]{5,}\.[\w-]+\.[\w-]+|"
    r"[a-z]{2,12}://[^\s/]*:[^\s/]+@)"
)


def suspicious(text):
    decoded = unicodedata.normalize("NFKC", unquote(text))
    if any(unicodedata.category(c)=="Cf" for c in decoded):
        return True
    if MARKERS.search(decoded):
        return True
    if re.search(r"(?i)\b(?:contraseña|clave|password|secreto?|api[ _-]?key|token|cookie|bearer)\b", decoded):
        return True
    return any(len(set(s))>=9 or any(i.isdigit() for i in s) for s in
               re.findall(r"[a-zA-Z0-9+/=_]{20,}", decoded))
