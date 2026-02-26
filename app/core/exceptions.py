class BookingConflictException(Exception):
    pass

class PasswordTooShortException(Exception):
    """Raised when the password is less than 8 characters."""
    def __init__(self, message="Password must be at least 8 characters long"):
        self.message = message
        super().__init__(self.message)

class InvalidEmailFormatException(Exception):
    """Raised when the email format is invalid."""
    def __init__(self, message="Invalid email format"):
        self.message = message
        super().__init__(self.message)

class ResourceNotFoundException(Exception):
    """Raised when a requested resource is not found."""
    def __init__(self, resource_name, resource_id):
        self.message = f"{resource_name} with ID {resource_id} not found."
        super().__init__(self.message)
