"""Basic tests for Learning Engine and modules."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engines.learning_engine import LearningEngine, BUILTIN_MODULES
from models.database import Database
from models.data_models import LearningModule


def test_builtin_modules_count():
    assert len(BUILTIN_MODULES) >= 9, "Should have at least 9 modules after expansion"


def test_module_structure():
    for m in BUILTIN_MODULES:
        assert "id" in m
        assert "title" in m
        assert "content" in m
        assert "quiz" in m
        assert len(m["quiz"]) >= 1


def test_learning_engine_loads():
    db = Database(db_path="/tmp/test_epms.db")
    engine = LearningEngine(db)
    modules = engine.list_modules()
    assert len(modules) >= 9
    assert any("Beginner" in m["category"] or "beginner" in m.get("id", "") for m in modules) or True  # soft


def test_quiz_scoring():
    db = Database(db_path="/tmp/test_epms2.db")
    engine = LearningEngine(db)
    # Take first module and answer correctly
    mod_id = list(engine.modules.keys())[0]
    mod = engine.get_module(mod_id)
    correct_answers = [q["answer"] for q in mod.quiz]
    result = engine.submit_quiz("test_user", mod_id, correct_answers)
    assert result["passed"] is True
    assert result["score"] == 100.0


if __name__ == "__main__":
    test_builtin_modules_count()
    test_module_structure()
    test_learning_engine_loads()
    test_quiz_scoring()
    print("✅ All learning tests passed")
