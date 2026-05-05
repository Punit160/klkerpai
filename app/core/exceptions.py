"""
Exceptions and error handling
"""


class KLKException(Exception):
    """Base exception for KLK Chatbot"""
    pass


class SchemaException(KLKException):
    """Schema-related exception"""
    pass


class ValidationException(KLKException):
    """Validation-related exception"""
    pass


class GenerationException(KLKException):
    """SQL generation exception"""
    pass


class LLMException(KLKException):
    """LLM service exception"""
    pass


class AmbiguityException(KLKException):
    """Ambiguity detection exception"""
    pass
