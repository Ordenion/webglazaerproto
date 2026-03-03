"""Tests for src.qa_site.validate."""

import json

from src.qa_site.validate import validate_response


class TestValidJSON:
    def test_valid_response_parses(self, sample_qa_json: str):
        qa, errors = validate_response(sample_qa_json)
        assert qa is not None
        assert qa.h1 == "Why Do I Wake Up at 3 AM?"
        assert qa.meta.topic == "sleep"

    def test_valid_response_with_matching_counts(self, sample_qa_dict: dict):
        raw = json.dumps(sample_qa_dict)
        qa, errors = validate_response(raw)
        assert qa is not None
        # The fixture has 3 sentences with boundary_present=True
        # Soft errors are possible but parse should succeed


class TestInvalidJSON:
    def test_not_json(self):
        qa, errors = validate_response("this is not json")
        assert qa is None
        assert any("Invalid JSON" in e for e in errors)

    def test_json_array(self):
        qa, errors = validate_response("[1, 2, 3]")
        assert qa is None
        assert any("Expected a JSON object" in e for e in errors)

    def test_missing_h1(self):
        data = {"short_answer": "hi.", "meta": {"topic": "", "boundary_present": False, "sentence_count": 1}}
        qa, errors = validate_response(json.dumps(data))
        assert qa is None
        assert any("h1" in str(e).lower() for e in errors)

    def test_missing_meta(self):
        data = {"h1": "Q?", "short_answer": "hi."}
        qa, errors = validate_response(json.dumps(data))
        assert qa is None
        assert any("meta" in str(e).lower() for e in errors)

    def test_wrong_type_for_boundary(self, sample_qa_dict: dict):
        sample_qa_dict["meta"]["boundary_present"] = [1, 2, 3]
        qa, errors = validate_response(json.dumps(sample_qa_dict))
        assert qa is None
        assert len(errors) > 0


class TestSentenceCounting:
    def test_mismatch_detected(self, sample_qa_dict: dict):
        sample_qa_dict["meta"]["sentence_count"] = 99
        qa, errors = validate_response(json.dumps(sample_qa_dict))
        # Should parse (soft error) but flag mismatch
        assert qa is not None
        assert any("sentence_count mismatch" in e for e in errors)

    def test_correct_count_no_mismatch(self, sample_qa_dict: dict):
        raw = json.dumps(sample_qa_dict)
        qa, errors = validate_response(raw)
        assert qa is not None
        count_errors = [e for e in errors if "sentence_count mismatch" in e]
        assert len(count_errors) == 0


class TestBoundaryDetection:
    def test_boundary_true_with_boundary_language(self, sample_qa_dict: dict):
        # The fixture already contains "speaking with a healthcare provider"
        qa, errors = validate_response(json.dumps(sample_qa_dict))
        assert qa is not None
        # No boundary mismatch error expected (has boundary language + boundary_present=True)

    def test_boundary_false_with_boundary_language(self, sample_qa_dict: dict):
        sample_qa_dict["meta"]["boundary_present"] = False
        qa, errors = validate_response(json.dumps(sample_qa_dict))
        assert qa is not None
        assert any("boundary_present is false" in e for e in errors)
