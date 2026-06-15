from python_ai.app import calculate_progress_by_subject


def test_progress_basic_completed():
    subjects = [{"id": "s1", "name": "Python"}]
    academic_tasks = [
        {"id": "t1", "subject_id": "s1", "status": "completed"},
        {"id": "t2", "subject_id": "s1", "status": "pending"},
    ]
    out = calculate_progress_by_subject(subjects=subjects, academic_tasks=academic_tasks)
    assert out["subjects"][0]["progress_percent"] == 50.0


def test_progress_no_tasks_is_zero():
    subjects = [{"id": "s1", "name": "Python"}]
    academic_tasks = []
    out = calculate_progress_by_subject(subjects=subjects, academic_tasks=academic_tasks)
    assert out["subjects"][0]["total_tasks"] == 0
    assert out["subjects"][0]["progress_percent"] == 0.0


def test_weighted_progress_by_load_hours():
    # s1: 100% com 80h ; s2: 0% com 20h  ->  ponderado = 80% ; média simples = 50%
    subjects = [
        {"id": "s1", "name": "Python", "load_hours": 80},
        {"id": "s2", "name": "Redes", "load_hours": 20},
    ]
    academic_tasks = [
        {"id": "t1", "subject_id": "s1", "status": "completed"},
        {"id": "t2", "subject_id": "s2", "status": "pending"},
    ]
    out = calculate_progress_by_subject(subjects=subjects, academic_tasks=academic_tasks)
    assert out["overall_progress_percent"] == 50.0
    assert out["weighted_progress_percent"] == 80.0


def test_weighted_falls_back_to_simple_without_load():
    subjects = [
        {"id": "s1", "name": "A"},
        {"id": "s2", "name": "B"},
    ]
    academic_tasks = [
        {"id": "t1", "subject_id": "s1", "status": "completed"},
        {"id": "t2", "subject_id": "s2", "status": "pending"},
    ]
    out = calculate_progress_by_subject(subjects=subjects, academic_tasks=academic_tasks)
    assert out["weighted_progress_percent"] == out["overall_progress_percent"] == 50.0
