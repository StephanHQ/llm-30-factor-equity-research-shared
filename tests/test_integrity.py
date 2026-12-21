"""
Unit tests for IntegrityValidator (SHA-256 quote grounding and AST calculation verifier).
"""

from src.schemas.core import (
    EvidenceCitationObject,
    GroundingObject,
    StrictCalculationObject,
    StrictNumberObject,
)
from src.integrity.validator import IntegrityValidator


def test_verify_grounding_success():
    doc_text = "The quick brown fox jumps over the lazy dog."
    quote = "fox jumps over"
    start = doc_text.find(quote)
    end = start + len(quote)
    q_hash = IntegrityValidator.compute_sha256(quote)

    grounding = EvidenceCitationObject(
        citation_id="CITE-01",
        source_doc="sample.txt",
        source_name="sample.txt",
        exact_verbatim_quote=quote,
        quote_char_start=start,
        quote_char_end=end,
        sha256_hash=q_hash,
    )
    doc_store = {"sample.txt": doc_text}

    is_valid, msg = IntegrityValidator.verify_grounding(grounding, doc_store)
    assert is_valid is True
    assert "passed" in msg.lower()


def test_verify_grounding_hash_failure():
    doc_text = "The quick brown fox jumps over the lazy dog."
    quote = "fox jumps over"
    start = doc_text.find(quote)
    end = start + len(quote)
    fake_hash = "a" * 64

    grounding = EvidenceCitationObject(
        citation_id="CITE-02",
        source_doc="sample.txt",
        exact_verbatim_quote=quote,
        quote_char_start=start,
        quote_char_end=end,
        sha256_hash=fake_hash,
    )
    doc_store = {"sample.txt": doc_text}

    is_valid, msg = IntegrityValidator.verify_grounding(grounding, doc_store)
    assert is_valid is False
    assert "mismatch" in msg.lower()


def test_verify_calculation_division():
    calc = StrictCalculationObject(
        calculation_type="division",
        inputs=[
            StrictNumberObject(raw_numerical_value=14.0, unit="multiple_x", raw_text_representation="14.0"),
            StrictNumberObject(raw_numerical_value=24.0, unit="multiple_x", raw_text_representation="24.0"),
        ],
        applied_formula_text="14.0 / 24.0",
        calculated_output=14.0 / 24.0,
    )
    is_valid, msg = IntegrityValidator.verify_calculation(calc)
    assert is_valid is True


def test_verify_ast_calculation_with_variables():
    calc = StrictCalculationObject(
        calculation_id="CALC-AST-SPREAD",
        metric_name="ROIC-WACC Spread",
        ast_expression="roic - wacc",
        input_values={"roic": 16.5, "wacc": 8.0},
        computed_result=8.5,
    )
    is_valid, msg = IntegrityValidator.verify_calculation(calc)
    assert is_valid is True


def test_verify_calculation_error():
    calc = StrictCalculationObject(
        calculation_type="division",
        inputs=[
            StrictNumberObject(raw_numerical_value=14.0, unit="multiple_x", raw_text_representation="14.0"),
            StrictNumberObject(raw_numerical_value=24.0, unit="multiple_x", raw_text_representation="24.0"),
        ],
        applied_formula_text="14.0 / 24.0",
        calculated_output=999.0,  # Intentional error
    )
    is_valid, msg = IntegrityValidator.verify_calculation(calc)
    assert is_valid is False
    assert "error" in msg.lower() or "mismatch" in msg.lower()
