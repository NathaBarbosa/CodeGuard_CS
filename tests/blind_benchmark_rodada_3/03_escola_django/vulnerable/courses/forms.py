def clean_course_code(code):
    if not code or len(code) > 20:
        raise ValueError("Invalid code")
    return code.upper()
