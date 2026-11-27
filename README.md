# PW1 – Lexical Analysis (Compiler Design)

**Student:** YOUR NAME HERE
**Group:** YOUR GROUP HERE
**Language:** Python 3

## Repository content

| File | Description |
|---|---|
| `lexer.py` | Python lexical analyzer (Exercises 3 and 4) |
| `output.txt` | Output of `python lexer.py` for all tests |
| `README.md` | Report with answers to the theoretical questions |

Run with: `python lexer.py`

---

## Exercise 1: Identify tokens

```c
int x = 25;
float y = x + 3.5;
if (y > 20) {
y = y - 1;
}
```

**1 and 2. Lexemes and token types**

| Lexeme | Token type |
|---|---|
| `int`, `float`, `if` | KEYWORD |
| `x`, `y` | IDENTIFIER |
| `=` | ASSIGNMENT_OPERATOR |
| `25`, `20`, `1` | INTEGER |
| `3.5` | REAL (FLOAT) |
| `+`, `-` | ARITHMETIC_OPERATOR |
| `>` | RELATIONAL_OPERATOR |
| `;`, `(`, `)`, `{`, `}` | SEPARATOR |

Sequence of lexemes:
`int x = 25 ; float y = x + 3.5 ; if ( y > 20 ) { y = y - 1 ; }`

**3. Keywords and identifiers**
- Keywords: `int`, `float`, `if`
- Identifiers: `x`, `y`

**4. Constants**
- Integer constants: 3 (`25`, `20`, `1`)
- Floating-point constants: 1 (`3.5`)

**5. `=` vs `==`**
`=` is the assignment operator: it stores a value in a variable. `==` is a relational (comparison) operator: it tests equality and gives true or false. The lexer must read `==` as one single token, not as two `=`.

**6. Role of whitespace**
Whitespace separates lexemes (`int x` is not `intx`) but it produces no token. The lexical analyzer ignores it.

---

## Exercise 2: Token patterns

| Token | Example | Regular expression |
|---|---|---|
| Identifier | `total`, `x1` | `[A-Za-z_][A-Za-z0-9_]*` |
| Integer | `25`, `100` | `[0-9]+` |
| Real number | `3.14`, `0.5` | `[0-9]+\.[0-9]+` |
| Addition operator | `+` | `\+` |
| Relational operators | `<`, `>=`, `==` | `==\|!=\|<=\|>=\|<\|>` |
| Assignment operator | `=` | `=` |
| Separator | `;`, `,`, `(`, `)` | `[;,(){}]` |

**Why is `>=` one token?**
`>=` is a single operator with one meaning ("greater than or equal"). If it were split into `>` and `=`, the parser would see a comparison followed by an assignment, which changes the meaning and causes a syntax error. This is the longest-match rule.

---

## Exercise 3, Part B: Questions about the implementation

1. **Purpose of `TOKEN_SPECIFICATION`:** it is the list that defines every token type with its regular expression. The program joins all of them into one big pattern using named groups.
2. **Why the identifier pattern differs from the number pattern:** they follow different rules. An identifier starts with a letter or `_` and may contain letters, digits and `_`. A number starts with a digit and contains only digits (with an optional fractional part).
3. **`re.finditer()`:** it scans the string from left to right and returns an iterator of match objects, one for each successive match, with the matched text and its position.
4. **Why keywords are checked after identifiers:** keywords (`if`, `int`, ...) have the same form as identifiers. The lexer first recognizes the word with the identifier pattern, then checks whether it belongs to the `KEYWORDS` set and changes its type to KEYWORD.
5. **Purpose of `INVALID`:** it catches any character that matches no other pattern (for example `@`, `#`), so the analyzer can report a lexical error instead of ignoring it or crashing. It must be the last pattern.
6. **Line and column of errors:** implemented in `lexer.py`. The variable `line` is increased at each newline, `line_start` stores the index where the current line starts, and `column = match.start() - line_start + 1`.

---

## Part C: Tests

Full output is in `output.txt`.

| Test | Input | Tokens | Lexical errors |
|---|---|---|---|
| 1 | `int x = 12;` | KEYWORD `int`, IDENTIFIER `x`, ASSIGNMENT `=`, NUMBER `12`, SEPARATOR `;` | None |
| 2 | `float result = 3.14 + value;` | KEYWORD `float`, IDENTIFIER `result`, ASSIGNMENT `=`, NUMBER `3.14`, OPERATOR `+`, IDENTIFIER `value`, SEPARATOR `;` | None |
| 3 | `if (x >= 10) {` / `x = x - 1;` / `}` | KEYWORD `if`, SEPARATOR `(`, IDENTIFIER `x`, OPERATOR `>=`, NUMBER `10`, SEPARATOR `)`, SEPARATOR `{`, IDENTIFIER `x`, ASSIGNMENT `=`, IDENTIFIER `x`, OPERATOR `-`, NUMBER `1`, SEPARATOR `;`, SEPARATOR `}` | None |
| 4 | `int 2x = 10;` | KEYWORD `int`, ASSIGNMENT `=`, NUMBER `10`, SEPARATOR `;` | line 1, column 5: invalid identifier `2x` |
| 5 | `int x = 10 @ 2;;` | KEYWORD `int`, IDENTIFIER `x`, ASSIGNMENT `=`, NUMBER `10`, NUMBER `2`, SEPARATOR `;`, SEPARATOR `;` | line 1, column 12: invalid character `@` |

### Explanation of the lexical errors

- **Test 4 (`2x`):** an identifier cannot start with a digit. With the original code from the assignment, `2x` is not detected as an error: it gives `NUMBER 2` followed by `IDENTIFIER x`. So I added an `INVALID_ID` pattern (`\d+[A-Za-z_][A-Za-z0-9_]*`) placed before `NUMBER` to report it as one invalid lexeme.
- **Test 5 (`@`):** the character `@` does not belong to the language alphabet, so it is matched by the `INVALID` pattern and reported with its position. The double `;;` is **not** a lexical error: each `;` is a valid separator. An empty statement would be a matter for the syntax analyzer.

### Note on the original code

In the original code, `OPERATOR` (which contains `==`) is placed before `ASSIGNMENT` (`=`), so `==` is recognized as one token. Inside `OPERATOR`, the longer operators (`==|!=|<=|>=`) are placed before the single-character ones (`<`, `>`), which respects the longest-match rule.

---

## Exercise 4: Improved lexical analyzer

Implemented in `lexer.py`:

- **Comments:** `//` comments are matched by `COMMENT` and ignored.
- **Line numbers:** each token is stored as `(type, lexeme, line)`.
- **Error reporting:** invalid characters and invalid identifiers are reported with line and column.
- **Statistics:** total number of tokens and number per type using `collections.Counter`.

Example: `int x = 10; // initialize x` / `float y = 2.5;`
Result: 10 tokens (KEYWORD: 2, IDENTIFIER: 2, ASSIGNMENT: 2, NUMBER: 2, SEPARATOR: 2). The comment is ignored and the second line tokens have line number 2.

---

## Exercise 5: Maximal munch

```
a = b >= 10;
c == d;
```

1. **Why must `>=` be one token?** It is one operator meaning "greater than or equal". Splitting it into `>` and `=` would change the meaning and produce a syntax error.
2. **Why must `==` be distinguished from two assignments?** `==` compares two values, while `=` `=` would be two consecutive assignments, which is invalid. They have different meanings.
3. **If `>` were recognized before `>=`:** the regex alternation tries alternatives from left to right, so it would match only `>`, and `=` would become a separate token. `b >= 10` would be read as `b > = 10`, which is wrong.
4. **Other examples:** `++` and `+`, `<=` and `<`, `!=` and `!`, `->` and `-`, `<<` and `<`.

In my output for `c == d;`, the lexer produces `OPERATOR '=='` as one token, as required.
