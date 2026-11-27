import re
from collections import Counter

KEYWORDS = {"if", "else", "while", "int", "float"}

# Order matters: longer patterns must come before their prefixes (maximal munch)
TOKEN_SPECIFICATION = [
    ("COMMENT",    r"//[^\n]*"),
    ("NEWLINE",    r"\n"),
    ("WHITESPACE", r"[ \t\r]+"),
    ("INVALID_ID", r"\d+[A-Za-z_][A-Za-z0-9_]*"),   # e.g. 2x
    ("NUMBER",     r"\d+\.\d+|\d+"),
    ("IDENTIFIER", r"[A-Za-z_][A-Za-z0-9_]*"),
    ("OPERATOR",   r"==|!=|<=|>=|[+\-*/<>]"),
    ("ASSIGNMENT", r"="),
    ("SEPARATOR",  r"[;,(){}]"),
    ("INVALID",    r"."),
]

PATTERN = "|".join(f"(?P<{name}>{regex})" for name, regex in TOKEN_SPECIFICATION)


def lexical_analysis(source_code):
    tokens = []
    errors = []
    line = 1
    line_start = 0

    for match in re.finditer(PATTERN, source_code):
        token_type = match.lastgroup
        lexeme = match.group()
        column = match.start() - line_start + 1

        if token_type == "NEWLINE":
            line += 1
            line_start = match.end()
            continue
        if token_type in ("WHITESPACE", "COMMENT"):
            continue
        if token_type == "INVALID_ID":
            errors.append(
                f"Lexical error at line {line}, column {column}: "
                f"invalid identifier '{lexeme}'"
            )
            continue
        if token_type == "INVALID":
            errors.append(
                f"Lexical error at line {line}, column {column}: "
                f"invalid character '{lexeme}'"
            )
            continue
        if token_type == "IDENTIFIER" and lexeme in KEYWORDS:
            token_type = "KEYWORD"

        tokens.append((token_type, lexeme, line))

    return tokens, errors


def run(name, source):
    print("=" * 50)
    print(f"{name}")
    print("Source:")
    print(source)
    tokens, errors = lexical_analysis(source)
    print("\nTokens:")
    for t in tokens:
        print(f"  {t[0]:<12} {t[1]!r:<10} (line {t[2]})")
    if errors:
        print("\nErrors:")
        for e in errors:
            print("  " + e)
    else:
        print("\nErrors: none")
    stats = Counter(t[0] for t in tokens)
    print(f"\nTotal tokens: {len(tokens)}")
    for k, v in stats.items():
        print(f"  {k}: {v}")
    print()


if __name__ == "__main__":
    tests = [
        ("Test 1", "int x = 12;"),
        ("Test 2", "float result = 3.14 + value;"),
        ("Test 3", "if (x >= 10) {\n    x = x - 1;\n}"),
        ("Test 4", "int 2x = 10;"),
        ("Test 5", "int x = 10 @ 2;;"),
        ("Exercise 4", "int x = 10; // initialize x\nfloat y = 2.5;"),
        ("Exercise 5", "a = b >= 10;\nc == d;"),
    ]
    for name, src in tests:
        run(name, src)
