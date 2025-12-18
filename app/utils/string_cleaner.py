def clean_json_string(s: str) -> str:
    if not s:
        return "{}"

    s = s.replace("`", "")

    s = s.strip()
    if s.startswith('"') and s.endswith('"'):
        s = s[1:-1]

    s = s.encode().decode("unicode_escape")

    return s
