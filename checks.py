"""Data checks: stop loudly instead of changing a number silently."""


class DataError(Exception):
    """A problem in our data files."""
