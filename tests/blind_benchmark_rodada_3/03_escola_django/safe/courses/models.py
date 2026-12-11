from django.contrib.auth.hashers import make_password

class StudentAccount:
    def __init__(self, username, raw_password):
        self.username = username
        self.password_hash = make_password(raw_password)
