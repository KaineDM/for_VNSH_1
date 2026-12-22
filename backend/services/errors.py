class DuplicateUserError(Exception):
    def __init__(self, fields: set[str]) -> None:
        self.fields = fields
        super().__init__("Login or email is already registered")


class UserNotFoundError(Exception):
    pass


class PetNotFoundError(Exception):
    pass


class PetAlreadyOwnedError(Exception):
    pass
