"""Classify the language of one submission's source text by static inspection.

Nothing here runs the source. A program is parsed with ``ast.parse`` and, when
that fails, searched with fixed line patterns. A parse failure alone never
selects a class: other-language, Python and Python 2 evidence decide it.

The classes describe what the text is. Whether a class may be used in an
experiment is a separate policy (see ``tagent.data.eligibility`` and
data/quality/README.md).
"""

import ast
import html
import json
import re
import warnings
from dataclasses import dataclass, replace

# 1.1 (after the first validation round, see data/quality/README.md): a leading byte-order mark is
# ignored; errors found only when compiling (such as "return" outside a function) count as syntax
# errors; a module that defines things but never runs anything is questionable.
RULES_VERSION = "1.1"

# The grammar used is the running interpreter's. The audit script requires the
# sandbox's Python version so that "parses" means "parses where it would run".
MAX_SOURCE_CHARS = 200_000
MAX_LINE_CHARS = 2_000
MAX_LINES_SCANNED = 5_000

EMPTY = "empty"
VALID_PYTHON3 = "valid_python3"
PYTHON3_QUESTIONABLE = "python3_questionable"
PYTHON3_SYNTAX_ERROR = "python3_syntax_error"
PYTHON2 = "python2"
PYTHON_VERSION_AMBIGUOUS = "python_version_ambiguous"
NON_PYTHON = "non_python"
MIXED_LANGUAGE = "mixed_language"
CORRUPTED_OR_TRUNCATED = "corrupted_or_truncated"
AMBIGUOUS = "ambiguous"

CLASSIFICATIONS = (
    EMPTY, VALID_PYTHON3, PYTHON3_QUESTIONABLE, PYTHON3_SYNTAX_ERROR, PYTHON2,
    PYTHON_VERSION_AMBIGUOUS, NON_PYTHON, MIXED_LANGUAGE, CORRUPTED_OR_TRUNCATED, AMBIGUOUS,
)

# Thresholds, set on the Train development partition only.
MIN_OTHER_KINDS = 2          # distinct other-language indicators needed for non_python
MIN_PYTHON_KINDS = 2         # distinct Python indicators needed for python3_syntax_error
MIN_PYTHON_KINDS_MIXED = 3   # Python indicators that make an other-language source "mixed"
MIN_PYTHON2_KINDS = 2        # distinct Python 2 constructs needed for python2
STRUCTURE_RATIO = 0.4        # share of lines ending in ; { or } that counts as C-like structure
CONTROL_CHAR_RATIO = 0.02


@dataclass(frozen=True)
class SourceFinding:
    """What static inspection found in one source text."""

    classification: str
    detected_language: str
    reason_codes: tuple
    indicators: dict
    parse_error_type: str = ""
    parse_error_category: str = ""

    def indicators_json(self):
        """The indicators as compact JSON with sorted keys."""
        return json.dumps(self.indicators, sort_keys=True, separators=(",", ":"))


# ----- lexical masking -----------------------------------------------------------------------

def mask_python(text):
    """Blank Python comments and string contents, keeping line structure.

    Returns the masked text and whether a triple-quoted string was left open,
    which means the string boundaries in this text cannot be trusted.
    """
    out, i, n = [], 0, len(text)
    open_triple = False
    while i < n:
        ch = text[i]
        if ch == "#":
            while i < n and text[i] != "\n":
                out.append(" ")
                i += 1
        elif ch in "\"'":
            triple = text[i:i + 3] == ch * 3
            width = 3 if triple else 1
            out.append(ch * width)
            i += width
            closed = False
            while i < n:
                if text[i] == "\\" and i + 1 < n:
                    out.append("\n" if text[i + 1] == "\n" else "  ")
                    i += 2
                elif triple and text[i:i + 3] == ch * 3:
                    out.append(ch * 3)
                    i += 3
                    closed = True
                    break
                elif not triple and text[i] == ch:
                    out.append(ch)
                    i += 1
                    closed = True
                    break
                elif text[i] == "\n":
                    if not triple:
                        closed = True
                        break
                    out.append("\n")
                    i += 1
                else:
                    out.append(" ")
                    i += 1
            if triple and not closed:
                open_triple = True
        else:
            out.append(ch)
            i += 1
    return "".join(out), open_triple


def mask_c(text):
    """Blank C-style comments (/* */ and //) and string contents, keeping line structure."""
    out, i, n = [], 0, len(text)
    while i < n:
        ch = text[i]
        if text[i:i + 2] == "/*":
            end = text.find("*/", i + 2)
            end = n if end < 0 else end + 2
            out.append("".join("\n" if c == "\n" else " " for c in text[i:end]))
            i = end
        elif text[i:i + 2] == "//":
            while i < n and text[i] != "\n":
                out.append(" ")
                i += 1
        elif ch in "\"'":
            out.append(ch)
            i += 1
            while i < n and text[i] != "\n":
                if text[i] == "\\" and i + 1 < n and text[i + 1] != "\n":
                    out.append("  ")
                    i += 2
                elif text[i] == ch:
                    out.append(ch)
                    i += 1
                    break
                else:
                    out.append(" ")
                    i += 1
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def _lines(text):
    return [line[:MAX_LINE_CHARS] for line in text.split("\n")[:MAX_LINES_SCANNED]]


# ----- indicator patterns --------------------------------------------------------------------

def _compile(table):
    return [(language, kind, re.compile(pattern, flags)) for language, kind, pattern, flags in table]


GENERIC = "C-family"

# Looked for in text whose Python comments and strings are blanked, so a mention
# inside a Python comment, string or docstring does not count.
OTHER_PATTERNS = _compile([
    ("C/C++", "using_namespace", r"^\s*using\s+namespace\s+\w+\s*;", 0),
    ("C/C++", "c_main", r"^\s*(?:(?:int|void|signed)\s+main\s*\(|main\s*\([^)]*\)\s*\{)", 0),
    ("C/C++", "cout_cin", r"\b(?:cout\s*<<|cin\s*>>)", 0),
    ("C/C++", "scanf_printf", r"\b(?:scanf|printf)\s*\([^;]*\)\s*;", 0),
    ("C/C++", "typed_declaration",
     r"^\s*(?:unsigned\s+|const\s+)?(?:long\s+long|int|double|char|float|bool|string)\s+[A-Za-z_]\w*\s*[=;,\[].*;\s*$", 0),
    ("Java", "java_import", r"^\s*import\s+javax?\.[\w.*]+\s*;", 0),
    ("Java", "public_class", r"^\s*public\s+(?:final\s+)?class\s+\w+", 0),
    ("Java", "java_main", r"\bpublic\s+static\s+void\s+main\s*\(", 0),
    ("Java", "system_io", r"\bSystem\.(?:out|in)\b", 0),
    ("Java", "java_reader", r"\bnew\s+(?:Scanner|BufferedReader|StringTokenizer|PrintWriter)\b", 0),
    ("C#", "using_system", r"^\s*using\s+System(?:\.[\w.]+)?\s*;", 0),
    ("C#", "console_io", r"\bConsole\.(?:Write|Read)(?:Line)?\s*\(", 0),
    ("C#", "csharp_main", r"\bstatic\s+void\s+Main\s*\(", 0),
    ("JavaScript", "console_log", r"\bconsole\.log\s*\(", 0),
    ("JavaScript", "js_declaration", r"^\s*(?:var|let|const)\s+\w+\s*=.*;\s*$", 0),
    ("JavaScript", "js_function", r"^\s*function\s+\w*\s*\(.*\)\s*\{", 0),
    ("JavaScript", "process_stdin", r"\bprocess\.stdin\b", 0),
    ("PHP", "php_open", r"<\?php", 0),
    ("Perl/PHP", "dollar_variable", r"^\s*\$\w+\s*=.*;\s*$", 0),
    ("PHP", "php_stdin", r"\b(?:fscanf|fgets)\s*\(\s*STDIN\b", 0),
    ("Pascal", "pascal_program", r"^\s*program\s+\w+\s*;", re.IGNORECASE),
    ("Pascal", "pascal_block", r"^\s*(?:begin|end\.|end;)\s*$", re.IGNORECASE),
    ("Pascal", "pascal_io", r"\b(?:readln|writeln)\b", re.IGNORECASE),
    ("Pascal", "pascal_var", r"^\s*var\s*$|^\s*(?:var\s+)?\w+(?:\s*,\s*\w+)*\s*:\s*(?:integer|longint|int64|real|string|boolean)\s*;", re.IGNORECASE),
    ("Go", "go_package", r"^\s*package\s+main\s*$", 0),
    ("Go", "go_func", r"^\s*func\s+\w+\s*\(", 0),
    ("Go", "go_fmt", r"\bfmt\.(?:Print|Scan|Sscan|Fscan|Fprint)\w*\s*\(", 0),
    ("Rust", "rust_fn", r"^\s*fn\s+\w+\s*\(", 0),
    ("Rust", "rust_use", r"^\s*use\s+std::", 0),
    ("Rust", "rust_let_mut", r"\blet\s+mut\s+\w+", 0),
    ("Rust", "rust_println", r"\bprintln!\s*\(", 0),
    ("Kotlin", "kotlin_main", r"^\s*fun\s+main\s*\(", 0),
    ("Kotlin", "kotlin_readline", r"\breadLine\s*\(\s*\)\s*!!", 0),
    ("Ruby", "ruby_gets", r"\bgets\.(?:chomp|to_i|split|strip|to_s|to_f)\b", 0),
    ("Ruby", "ruby_puts", r"^\s*puts\s+\S", 0),
    ("Ruby", "ruby_end", r"^\s*end\s*$", 0),
    ("Ruby", "ruby_block", r"\.(?:each|times|map)\s+do\b|\bdo\s*\|\w+\|", 0),
    ("Perl", "perl_strict", r"^\s*use\s+(?:strict|warnings)\s*;", 0),
    ("Perl", "perl_my", r"^\s*my\s+[$@%(]", 0),
    ("Perl", "perl_stdin", r"<STDIN>|<>\s*;", 0),
    ("Haskell", "haskell_main", r"^\s*main\s*(?:::\s*IO\s*\(\)|=\s*(?:do|interact)\b)", 0),
    ("Haskell", "haskell_import", r"^\s*import\s+(?:qualified\s+)?(?:Data|Control|System|Text)\.\w+", 0),
    ("Haskell", "haskell_signature", r"^\s*\w+\s*::\s*.*->", 0),
    ("Scala", "scala_object", r"^\s*object\s+\w+\s*(?:extends\s+App\s*)?\{", 0),
    ("Scala", "scala_stdin", r"\bscala\.io\.StdIn\b|\bStdIn\.readLine\b", 0),
    ("OCaml", "ocaml_io", r"\b(?:Scanf\.scanf|Printf\.printf)\b", 0),
    ("OCaml", "ocaml_unit", r"^\s*let\s+\(\)\s*=", 0),
    (GENERIC, "c_style_for", r"^\s*for\s*\(.*;.*;.*\)", 0),
    (GENERIC, "brace_block", r"^\s*(?:if|while|for|else|do|switch)\b.*\{\s*$", 0),
])

# Preprocessor lines look like Python comments, so they are read from the raw
# text and count only when a non-comment indicator is also present.
PREPROCESSOR_PATTERNS = _compile([
    ("C/C++", "include", r"^\s*#\s*include\s*[<\"]", 0),
    ("C/C++", "define", r"^\s*#\s*define\s+\w+", 0),
])

PYTHON_PATTERNS = _compile([
    ("Python", "def", r"^\s*def\s+\w+\s*\(.*\)\s*(?:->.*)?:\s*$", 0),
    ("Python", "block_colon", r"^\s*(?:if|elif|else|for|while|try|except|finally|with|class)\b[^{]*:\s*(?:#.*)?$", 0),
    ("Python", "for_in", r"^\s*for\s+[\w,\s()]+\s+in\s+.+:", 0),
    ("Python", "input_call", r"\b(?:input|raw_input)\s*\(", 0),
    ("Python", "print", r"^\s*print\b", 0),
    ("Python", "import", r"^\s*(?:import\s+(?:sys|math|os|re|collections|itertools|heapq|bisect|functools|random"
                         r"|string|time|fractions|decimal|operator|copy|array|queue|io|typing|numpy)\b"
                         r"|from\s+\w+(?:\.\w+)*\s+import\s+)", 0),
    ("Python", "map_int", r"\bmap\s*\(\s*(?:int|str|float)\s*,", 0),
    ("Python", "split_call", r"\.split\s*\(", 0),
    ("Python", "range_call", r"\b(?:range|xrange)\s*\(", 0),
    ("Python", "elif", r"^\s*elif\b", 0),
    ("Python", "lambda", r"\blambda\b", 0),
    ("Python", "literals", r"\b(?:True|False|None)\b", 0),
    ("Python", "len_call", r"\blen\s*\(", 0),
    ("Python", "int_input", r"\b(?:int|float|str|list)\s*\(\s*input\s*\(", 0),
    ("Python", "list_comprehension", r"\[[^\]]*\bfor\b[^\]]*\bin\b", 0),
    ("Python", "str_methods", r"\.(?:join|strip|append|lower|upper|startswith|isdigit)\s*\(", 0),
])

PYTHON2_PATTERNS = _compile([
    ("Python 2", "print_statement",
     r"(?:^|[;:])\s*print\s+(?!(?:in|is|if|and|or|not|for|else)\b)[\"'\w]", 0),
    ("Python 2", "print_chevron", r"(?:^|[;:])\s*print\s*>>", 0),
    ("Python 2", "except_comma", r"^\s*except\s+[\w.]+\s*,\s*\w+\s*:", 0),
    ("Python 2", "backticks", r"`[^`\n]+`", 0),
    ("Python 2", "diamond_operator", r"<>", 0),
    ("Python 2", "exec_statement", r"^\s*exec\s+[\"'\w]", 0),
    ("Python 2", "raise_comma", r"^\s*raise\s+[\w.]+\s*,", 0),
    ("Python 2", "long_suffix", r"\b\d+[lL]\b", 0),
    ("Python 2", "raw_input", r"\braw_input\b", 0),
    ("Python 2", "xrange", r"\bxrange\b", 0),
    ("Python 2", "dict_iter_methods", r"\.(?:iteritems|itervalues|iterkeys|has_key)\s*\(", 0),
    ("Python 2", "py2_library_names", r"\b(?:sys\.maxint|string\.(?:letters|lowercase|uppercase|maketrans)|itertools\.(?:izip|imap))\b", 0),
    ("Python 2", "unicode_builtin", r"\b(?:unicode|unichr|basestring)\s*\(", 0),
])

# Names that exist only in Python 2, for sources that do parse.
PYTHON2_ONLY_NAMES = {
    "raw_input": "raw_input", "xrange": "xrange", "unicode": "unicode_builtin",
    "unichr": "unicode_builtin", "basestring": "unicode_builtin", "long": "long_builtin",
}
PYTHON2_ONLY_ATTRIBUTES = {
    "iteritems": "dict_iter_methods", "itervalues": "dict_iter_methods",
    "iterkeys": "dict_iter_methods", "has_key": "dict_iter_methods",
    "maxint": "py2_library_names", "izip": "py2_library_names", "imap": "py2_library_names",
}

VERSION_GUARD_NAMES = {"version_info", "hexversion", "version", "PY2", "PY3"}

OUTPUT_NAMES = {"print", "exit", "quit", "exec", "eval", "__import__", "open", "stdout", "pprint"}
OUTPUT_ATTRIBUTES = {"write", "writelines", "stdout", "exit", "_exit", "print"}

PARSE_ERROR_CATEGORIES = (
    ("outside function", "statement_outside_function"),
    ("outside loop", "statement_outside_loop"),
    ("not properly in loop", "statement_outside_loop"),
    ("duplicate argument", "duplicate_argument"),
    ("global declaration", "global_declaration_order"),
    ("nonlocal", "nonlocal_declaration"),
    ("outside async function", "await_outside_async"),
    ("missing parentheses in call to 'print'", "missing_print_parentheses"),
    ("missing parentheses in call to 'exec'", "missing_exec_parentheses"),
    ("multiple exception types must be parenthesized", "except_comma"),
    ("leading zeros in decimal integer literals", "leading_zero_literal"),
    ("unterminated triple-quoted", "unterminated_triple_quoted_string"),
    ("unterminated string literal", "unterminated_string"),
    ("unterminated f-string", "unterminated_string"),
    ("eol while scanning", "unterminated_string"),
    ("was never closed", "bracket_never_closed"),
    ("unmatched", "unmatched_bracket"),
    ("does not match opening parenthesis", "unmatched_bracket"),
    ("expected ':'", "expected_colon"),
    ("expected an indented block", "expected_indented_block"),
    ("unexpected indent", "unexpected_indent"),
    ("unindent does not match", "unindent_mismatch"),
    ("inconsistent use of tabs", "tab_space_mix"),
    ("invalid non-printable character", "invalid_character"),
    ("invalid character", "invalid_character"),
    ("literal", "invalid_literal"),
    ("unexpected eof", "unexpected_eof"),
    ("unexpected character after line continuation", "line_continuation"),
    ("cannot assign to", "invalid_assignment_target"),
    ("f-string", "fstring_error"),
    ("null bytes", "null_bytes"),
    ("too many nested", "nesting_too_deep"),
    ("unicode error", "unicode_escape_error"),
    ("perhaps you forgot a comma", "invalid_syntax"),
    ("invalid syntax", "invalid_syntax"),
)
EOF_CATEGORIES = {"unexpected_eof", "bracket_never_closed", "unterminated_triple_quoted_string"}
PYTHON2_ERROR_KINDS = {
    "missing_print_parentheses": "print_statement",
    "missing_exec_parentheses": "exec_statement",
    "except_comma": "except_comma",
}


def _error_category(message):
    """Map a parser message to a fixed label, so no source text is recorded."""
    lowered = str(message).lower()
    for needle, category in PARSE_ERROR_CATEGORIES:
        if needle in lowered:
            return category
    return "other"


def _kinds(patterns, lines):
    """Return {language: sorted kinds} for the patterns that match any line."""
    found = {}
    for language, kind, pattern in patterns:
        if any(pattern.search(line) for line in lines):
            found.setdefault(language, set()).add(kind)
    return {language: sorted(kinds) for language, kinds in sorted(found.items())}


def _structure(lines):
    nonblank = [line.strip() for line in lines if line.strip()]
    semicolon = sum(1 for line in nonblank if line.endswith(";"))
    brace = sum(1 for line in nonblank if line.endswith("{") or line.startswith("}"))
    return {"nonblank_lines": len(nonblank), "semicolon_end": semicolon, "brace_lines": brace}


# ----- sources that parse --------------------------------------------------------------------

def _bound_names(tree):
    bound = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
            bound.add(node.id)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            bound.add(node.name)
        elif isinstance(node, ast.alias):
            bound.add((node.asname or node.name).split(".")[0])
        elif isinstance(node, ast.arg):
            bound.add(node.arg)
    return bound


def _guarded_nodes(tree):
    """Nodes under a version check, or in a try body whose handlers catch a NameError.

    These are the usual ways a Python 3 program stays compatible with Python 2,
    so Python 2 names found there are not evidence of a Python 2 program.
    """
    guarded = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.If):
            mentioned = {n.id for n in ast.walk(node.test) if isinstance(n, ast.Name)}
            mentioned |= {n.attr for n in ast.walk(node.test) if isinstance(n, ast.Attribute)}
            if mentioned & VERSION_GUARD_NAMES:
                for child in node.body + node.orelse:
                    guarded.update(id(n) for n in ast.walk(child))
            continue
        if not isinstance(node, ast.Try):
            continue
        catches = False
        for handler in node.handlers:
            names = [n.id for n in ast.walk(handler.type) if isinstance(n, ast.Name)] if handler.type else []
            if handler.type is None or {"NameError", "Exception", "BaseException"} & set(names):
                catches = True
        if catches:
            for child in node.body:
                guarded.update(id(n) for n in ast.walk(child))
    return guarded


def _python2_kinds_in_tree(tree):
    bound, guarded, kinds = _bound_names(tree), _guarded_nodes(tree), set()
    for node in ast.walk(tree):
        if id(node) in guarded:
            continue
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            if node.id in PYTHON2_ONLY_NAMES and node.id not in bound:
                kinds.add(PYTHON2_ONLY_NAMES[node.id])
        elif isinstance(node, ast.Attribute) and node.attr in PYTHON2_ONLY_ATTRIBUTES:
            kinds.add(PYTHON2_ONLY_ATTRIBUTES[node.attr])
        elif (isinstance(node, ast.BinOp) and isinstance(node.op, ast.RShift)
              and isinstance(node.left, ast.Name) and node.left.id == "print" and "print" not in bound):
            kinds.add("print_chevron")
    return sorted(kinds)


INERT_DECORATORS = {"classmethod", "staticmethod", "property"}


def _defines_only(statement):
    """Whether a top-level statement only defines or imports something, so running it does nothing."""
    if isinstance(statement, (ast.Import, ast.ImportFrom, ast.Pass)):
        return True
    if isinstance(statement, ast.Expr) and isinstance(statement.value, ast.Constant):
        return True
    if isinstance(statement, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return all(isinstance(d, ast.Name) and d.id in INERT_DECORATORS for d in statement.decorator_list)
    if isinstance(statement, ast.ClassDef):
        return not statement.decorator_list and all(_defines_only(child) for child in statement.body)
    return False


def _questionable_reasons(tree):
    """Reasons a parsing source may not be a meaningful program."""
    if not tree.body:
        return ["no_statements"]
    nodes = list(ast.walk(tree))
    if not any(isinstance(node, ast.Call) for node in nodes):
        return ["no_calls"]
    if all(_defines_only(statement) for statement in tree.body):
        return ["no_top_level_code"]
    names = {node.id for node in nodes if isinstance(node, ast.Name)}
    attributes = {node.attr for node in nodes if isinstance(node, ast.Attribute)}
    if not (names & OUTPUT_NAMES) and not (attributes & OUTPUT_ATTRIBUTES):
        return ["no_output_construct"]
    return []


def _parse(source):
    """Parse and compile without running. Returns (tree or None, error type, error category).

    Some errors, such as ``return`` outside a function, are found only when the
    parsed tree is compiled. Then the tree is returned together with the error.
    Compiling builds a code object and does not execute it.
    """
    tree = None
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            tree = ast.parse(source)
            compile(tree, "<submission>", "exec", dont_inherit=True)
            return tree, "", ""
    except SyntaxError as error:          # includes IndentationError and TabError
        return tree, type(error).__name__, _error_category(error.msg)
    except (ValueError, RecursionError, MemoryError) as error:
        return tree, type(error).__name__, _error_category(error)


# ----- classification ------------------------------------------------------------------------

def _best_language(other):
    """The specific language with the most indicators, or the generic family."""
    specific = {language: kinds for language, kinds in other.items() if language != GENERIC}
    if not specific:
        return "C-family (unspecified)" if other else "unknown"
    return sorted(specific.items(), key=lambda item: (-len(item[1]), item[0]))[0][0]


def classify_source(source):
    """Return the SourceFinding for one source text. Never raises on bad input."""
    if source is None or not str(source).strip():
        reason = "missing_source" if source is None else "whitespace_only"
        return SourceFinding(EMPTY, "none", (reason,), {})
    source = str(source)
    if len(source) > MAX_SOURCE_CHARS:
        return SourceFinding(AMBIGUOUS, "unknown", ("oversized",), {"chars": len(source)})
    if source.startswith("\ufeff"):
        # A byte-order mark at the start of a file is not part of the program.
        finding = classify_source(source[1:])
        return replace(finding, reason_codes=finding.reason_codes + ("leading_byte_order_mark",))

    tree, error_type, error_category = _parse(source)
    if tree is not None:
        return _classify_parsed(tree, error_type, error_category)
    return _classify_unparsed(source, error_type, error_category)


def _classify_parsed(tree, error_type, error_category):
    python2 = _python2_kinds_in_tree(tree)
    if len(python2) >= MIN_PYTHON2_KINDS:
        return SourceFinding(PYTHON2, "Python 2", ("python2_only_names",), {"python2": python2},
                             error_type, error_category)
    if python2:
        return SourceFinding(PYTHON_VERSION_AMBIGUOUS, "Python (version unclear)",
                             ("single_python2_construct",), {"python2": python2}, error_type, error_category)
    if error_type == "SyntaxError":
        return SourceFinding(PYTHON3_SYNTAX_ERROR, "Python 3", ("compile_stage_error",), {}, error_type, error_category)
    if error_type:
        return SourceFinding(AMBIGUOUS, "Python 3?", ("compile_check_failed",), {}, error_type, error_category)
    questionable = _questionable_reasons(tree)
    if questionable:
        return SourceFinding(PYTHON3_QUESTIONABLE, "Python 3", tuple(questionable), {})
    return SourceFinding(VALID_PYTHON3, "Python 3", (), {})


def _corruption_reasons(source, error_category):
    reasons = []
    if "\x00" in source:
        reasons.append("null_bytes")
    if "�" in source:
        reasons.append("replacement_characters")
    control = sum(1 for ch in source if ord(ch) < 32 and ch not in "\t\n\r\f")
    if control / len(source) > CONTROL_CHAR_RATIO:
        reasons.append("control_characters")
    if re.search(r"&(?:lt|gt|amp|quot|#39|#34);", source):
        if _parse(html.unescape(source))[1] == "":
            reasons.append("html_escaped")
    return reasons


def _classify_unparsed(source, error_type, error_category):
    def finding(classification, language, reasons, indicators):
        return SourceFinding(classification, language, tuple(reasons), indicators, error_type, error_category)

    corruption = _corruption_reasons(source, error_category)
    if corruption:
        return finding(CORRUPTED_OR_TRUNCATED, "unknown", corruption, {})

    python_view, open_triple = mask_python(source)
    python_lines = _lines(python_view)
    other = _kinds(OTHER_PATTERNS, python_lines)
    structure = _structure(python_lines)
    preprocessor = _kinds(PREPROCESSOR_PATTERNS, _lines(source))

    python_in_view = _kinds(PYTHON_PATTERNS, python_lines).get("Python", [])
    lines_seen = structure["nonblank_lines"]
    c_like = lines_seen >= 3 and (structure["semicolon_end"] + structure["brace_lines"]) / lines_seen >= STRUCTURE_RATIO
    # Python allows a trailing semicolon, so semicolons alone do not make Python-looking text C-like.
    if c_like and (structure["brace_lines"] or len(python_in_view) < MIN_PYTHON_KINDS):
        other.setdefault(GENERIC, [])
        other[GENERIC] = sorted(set(other[GENERIC]) | {"c_like_structure"})
    if other and preprocessor:       # a preprocessor line counts only alongside non-comment evidence
        merged = set(other.get("C/C++", [])) | set(preprocessor["C/C++"])
        other["C/C++"] = sorted(merged)
        other = dict(sorted(other.items()))

    # Python evidence is read outside C comments when the text looks like another language.
    python = _kinds(PYTHON_PATTERNS, _lines(mask_c(source))).get("Python", []) if other else python_in_view
    python2 = set(_kinds(PYTHON2_PATTERNS, python_lines).get("Python 2", []))
    if error_category in PYTHON2_ERROR_KINDS:
        python2.add(PYTHON2_ERROR_KINDS[error_category])
    python2 = sorted(python2)

    indicators = {"other": other, "python": python, "python2": python2, "structure": structure}
    if preprocessor and not other:
        indicators["preprocessor_only"] = preprocessor["C/C++"]
    extra = ["eof_error"] if error_category in EOF_CATEGORIES else []

    other_kinds = sum(len(kinds) for kinds in other.values())
    specific_kinds = sum(len(kinds) for language, kinds in other.items() if language != GENERIC)
    language = _best_language(other)

    if other_kinds >= MIN_OTHER_KINDS and specific_kinds >= 1:
        if open_triple:
            return finding(AMBIGUOUS, f"{language}?", ["lexical_boundary_uncertain"] + extra, indicators)
        if len(python) >= MIN_PYTHON_KINDS_MIXED:
            return finding(MIXED_LANGUAGE, f"Python + {language}",
                           ["other_language_and_python_evidence"] + extra, indicators)
        return finding(NON_PYTHON, language, ["other_language_evidence"] + extra, indicators)
    if other_kinds and not specific_kinds and len(python) >= MIN_PYTHON_KINDS_MIXED and not python2:
        # Python written with braces or C-style loops: a Python attempt, not another language.
        return finding(PYTHON3_SYNTAX_ERROR, "Python 3", ["python_with_c_style_syntax"] + extra, indicators)
    if other_kinds:
        return finding(AMBIGUOUS, f"{language}?", ["weak_other_language_evidence"] + extra, indicators)
    if len(python2) >= MIN_PYTHON2_KINDS:
        return finding(PYTHON2, "Python 2", ["python2_constructs"] + extra, indicators)
    if python2:
        return finding(PYTHON_VERSION_AMBIGUOUS, "Python (version unclear)",
                       ["single_python2_construct"] + extra, indicators)
    if len(python) >= MIN_PYTHON_KINDS:
        return finding(PYTHON3_SYNTAX_ERROR, "Python 3", ["python_evidence_only"] + extra, indicators)
    reason = "preprocessor_only" if preprocessor else "insufficient_evidence"
    return finding(AMBIGUOUS, "unknown", [reason] + extra, indicators)


def classify_many(sources):
    """Classify a list of sources, in order. Used by the audit's worker processes."""
    return [classify_source(source) for source in sources]
