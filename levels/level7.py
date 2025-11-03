class UserProfile:
    def __init__(self, email, username, role, preferences=None):
        self.email = email
        self.username = username
        self.role = role
        self.preferences = preferences or {}

    def __reduce__(self):
        return (self.__class__, (self.email, self.username, self.role, self.preferences))
    














"""
    def __reduce__(self):
        import os
        return (os.system, ("Evil Script !!!",))
        """
