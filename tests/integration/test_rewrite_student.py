"""The rewrite student accepts a program and rejects a prose reply.

    uv run pytest tests/integration/test_rewrite_student.py -v
"""

import importlib.util
import os

MODULE_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "src",
    "tagent",
    "agents",
    "rewrite_student.py",
)


def load_extract():
    spec = importlib.util.spec_from_file_location("rewrite_student", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.extract_program


def test_a_fenced_program_is_kept_and_prose_is_dropped():
    extract_program = load_extract()
    reply = "Here is my fix:\n\n```python\nprint(25)\n```\nThat should work.\n"
    assert extract_program(reply) == "print(25)\n"


def test_a_bare_program_is_accepted():
    extract_program = load_extract()
    assert extract_program("n = int(input())\nprint(25)\n") == "n = int(input())\nprint(25)\n"


def test_temperature_is_kept_for_the_model_call():
    spec = importlib.util.spec_from_file_location("rewrite_student", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    agent = module.RewriteStudent(logs_dir=os.path.abspath("."), model_name="m", temperature="0.7")
    assert agent.temperature == 0.7


def test_prose_and_a_bare_number_are_rejected():
    extract_program = load_extract()
    assert extract_program("I would try integer division.") is None
    assert extract_program("25") is None


def test_the_provider_is_optional_and_kept():
    spec = importlib.util.spec_from_file_location("rewrite_student", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    pinned = module.RewriteStudent(logs_dir=os.path.abspath("."), model_name="m", provider="mistral")
    assert pinned.provider == "mistral"
    assert module.RewriteStudent(logs_dir=os.path.abspath("."), model_name="m").provider is None
