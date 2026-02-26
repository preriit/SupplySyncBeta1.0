def validate_choices(value, choices):
    for choice in choices:
        if choice[0] == value:
            return True
    return False
