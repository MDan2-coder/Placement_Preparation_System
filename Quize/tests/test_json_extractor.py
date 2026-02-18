from ai_question_generator import _extract_json_from_text

examples = [
    ('valid json array', '[{"question": "Q1", "options": ["A","B","C","D"], "topic": "Python"}]'),
    ('wrapped json', 'Here are the questions:\n[{"question": "Q1", "options": ["A","B","C","D"], "topic": "Python"}]\nThank you.'),
    ('prose plus array', 'Some prose {not json: true} and then [1,2,3]'),
    ('malformed', 'Completely malformed output: "question":"no braces"')
]

for name, ex in examples:
    try:
        res = _extract_json_from_text(ex)
        print(f"{name}: parsed ->", res)
    except Exception as e:
        print(f"{name}: failed -> {e}")
