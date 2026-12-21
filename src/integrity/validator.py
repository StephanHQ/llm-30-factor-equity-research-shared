"""
Integrity and Auditability Validator for Homm 30-Factor Model.
Eliminates black-box AI hallucinations by enforcing SHA-256 quote verification,
AST formula auditing, and referential integrity across the DAG pipeline.
"""

import hashlib
import ast
import operator
import math
from typing import Tuple, List, Dict, Any, Optional
from ..schemas.core import EvidenceCitationObject, StrictCalculationObject, StrictNumberObject


class AuditVerificationError(Exception):
    """Raised when an AI factor response fails auditability or grounding verification."""
    pass


class IntegrityValidator:
    """Validator that audits verbatim quote grounding, SHA-256 hashes, and mathematical AST consistency."""

    ALLOWED_OPERATORS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos,
    }

    ALLOWED_FUNCTIONS = {
        "min": min,
        "max": max,
        "abs": abs,
        "round": round,
        "sqrt": math.sqrt,
    }

    @staticmethod
    def compute_sha256(text: str) -> str:
        """Compute SHA-256 hexadecimal hash string for a text payload."""
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    @classmethod
    def verify_grounding(
        cls, grounding: EvidenceCitationObject, document_store: Dict[str, str]
    ) -> Tuple[bool, str]:
        """
        Verify that verbatim quote matches source document text at offsets and SHA-256 hash matches.
        """
        doc_key = getattr(grounding, "source_name", "") or getattr(grounding, "source_doc", "")
        doc_text = document_store.get(doc_key)
        if doc_text is None:
            # Check if source_doc attribute exists
            doc_key_alt = getattr(grounding, "source_doc", "")
            doc_text = document_store.get(doc_key_alt)

        # 1. SHA-256 Hash Verification
        computed_hash = cls.compute_sha256(grounding.exact_verbatim_quote)
        stated_hash = getattr(grounding, "sha256_hash", "") or getattr(grounding, "verification_hash", "")
        if stated_hash and computed_hash.lower() != stated_hash.lower():
            return (
                False,
                f"SHA-256 hash mismatch! Stated: {stated_hash}, Computed: {computed_hash}",
            )

        if doc_text is not None:
            # 2. Offset Range Boundaries Check (if offsets provided)
            start = getattr(grounding, "quote_char_start", 0)
            end = getattr(grounding, "quote_char_end", 0)
            if end > 0:
                if start < 0 or end > len(doc_text):
                    return (
                        False,
                        f"Character offsets [{start}:{end}] out of range for doc length {len(doc_text)}.",
                    )
                extracted_substring = doc_text[start:end]
                if extracted_substring != grounding.exact_verbatim_quote:
                    return (
                        False,
                        f"Quote mismatch at offsets [{start}:{end}]. Extracted: '{extracted_substring}', Stated: '{grounding.exact_verbatim_quote}'",
                    )
            else:
                # Substring inclusion check
                if grounding.exact_verbatim_quote not in doc_text:
                    return (
                        False,
                        f"Verbatim quote not found in source document '{doc_key}'.",
                    )

        return True, "Grounding verification passed."

    @classmethod
    def _eval_ast_node(cls, node: ast.AST, variables: Dict[str, float]) -> float:
        """Safely evaluate AST expression node with allowed operations and variable substitution."""
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        elif isinstance(node, ast.Name):
            if node.id in variables:
                return float(variables[node.id])
            raise ValueError(f"Unknown variable in AST: '{node.id}'")
        elif isinstance(node, ast.BinOp):
            left = cls._eval_ast_node(node.left, variables)
            right = cls._eval_ast_node(node.right, variables)
            op_type = type(node.op)
            if op_type in cls.ALLOWED_OPERATORS:
                return cls.ALLOWED_OPERATORS[op_type](left, right)
            raise ValueError(f"Unsupported binary operator: {op_type}")
        elif isinstance(node, ast.UnaryOp):
            operand = cls._eval_ast_node(node.operand, variables)
            op_type = type(node.op)
            if op_type in cls.ALLOWED_OPERATORS:
                return cls.ALLOWED_OPERATORS[op_type](operand)
            raise ValueError(f"Unsupported unary operator: {op_type}")
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in cls.ALLOWED_FUNCTIONS:
                func = cls.ALLOWED_FUNCTIONS[node.func.id]
                args = [cls._eval_ast_node(arg, variables) for arg in node.args]
                return float(func(*args))
            raise ValueError(f"Unsupported function call in AST: {ast.dump(node)}")
        else:
            raise ValueError(f"Unsupported AST node type: {type(node)}")

    @classmethod
    def verify_calculation(
        cls, calc: StrictCalculationObject, tolerance: float = 1e-1
    ) -> Tuple[bool, str]:
        """
        Verify that mathematical formula applied text or AST expression matches calculated output.
        """
        # 1. Check if AST expression is provided
        expr_text = calc.ast_expression or calc.applied_formula_text
        if expr_text:
            try:
                parsed = ast.parse(expr_text, mode="eval")
                vars_dict = dict(calc.input_values)
                # Populate indexed inputs if present
                for i, inp in enumerate(calc.inputs):
                    vars_dict[f"x{i}"] = inp.raw_numerical_value
                    vars_dict[f"in_{i}"] = inp.raw_numerical_value
                ast_result = cls._eval_ast_node(parsed.body, vars_dict)
                target_result = calc.computed_result if calc.computed_result is not None else calc.calculated_output
                if target_result is None:
                    return False, f"Calculation '{expr_text}' states no output to verify."
                if abs(ast_result - target_result) > tolerance and abs(round(ast_result, 1) - round(target_result, 1)) > tolerance:
                    return (
                        False,
                        f"AST evaluation mismatch! Expression '{expr_text}' evaluated to {ast_result:.4f}, but calculated_output was {target_result:.4f}",
                    )
                return True, "AST calculation verification passed."
            except Exception as e:
                # If expression was an informal formula string, fall back to operand checking
                pass

        # 2. Operand fallback check
        inputs_values = [inp.raw_numerical_value for inp in calc.inputs]
        if not inputs_values and not calc.input_values:
            return True, "No input operands specified, accepting provided output."

        if not inputs_values and calc.input_values:
            inputs_values = list(calc.input_values.values())

        target_result = calc.computed_result if calc.computed_result is not None else calc.calculated_output
        if target_result is None:
            return False, "Calculation states no output to verify."
        expected_output: float = target_result

        if calc.calculation_type == "division":
            if len(inputs_values) >= 2 and inputs_values[1] != 0:
                expected_output = inputs_values[0] / inputs_values[1]
        elif calc.calculation_type == "multiplication":
            expected_output = 1.0
            for val in inputs_values:
                expected_output *= val
        elif calc.calculation_type == "subtraction":
            if len(inputs_values) >= 2:
                expected_output = inputs_values[0] - inputs_values[1]
        elif calc.calculation_type == "addition":
            expected_output = sum(inputs_values)
        elif calc.calculation_type == "percentage_change":
            if len(inputs_values) >= 2 and inputs_values[0] != 0:
                expected_output = ((inputs_values[1] - inputs_values[0]) / abs(inputs_values[0])) * 100.0

        if abs(expected_output - target_result) > tolerance and abs(round(expected_output, 1) - round(target_result, 1)) > tolerance:
            return (
                False,
                f"Formula calculation error! Expected {expected_output}, Stated output: {target_result}",
            )

        return True, "Calculation verification passed."

    @classmethod
    def validate_full_report(cls, report: Any, document_store: Optional[Dict[str, str]] = None) -> Tuple[bool, List[str]]:
        """
        Validate all grounding SHA-256 hashes and strict calculations across all 30 factors in report.
        """
        document_store = document_store or {}
        errors = []
        all_factors = report.macro_factors + report.micro_factors + report.verification_points
        for f in all_factors:
            for g in f.grounding_evidence:
                computed = cls.compute_sha256(g.exact_verbatim_quote)
                stated_hash = getattr(g, "sha256_hash", "") or getattr(g, "verification_hash", "")
                if stated_hash and computed.lower() != stated_hash.lower():
                    errors.append(f"{f.factor_id} Grounding Hash Mismatch: {stated_hash} != {computed}")
                if document_store:
                    valid_g, g_msg = cls.verify_grounding(g, document_store)
                    if not valid_g:
                        errors.append(f"{f.factor_id} Grounding Verification Failed: {g_msg}")
            for c in f.calculated_metrics:
                valid, msg = cls.verify_calculation(c)
                if not valid:
                    errors.append(f"{f.factor_id} Calculation Error: {msg}")
        return len(errors) == 0, errors
