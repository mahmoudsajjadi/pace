"""Optional third-party integrations for PACE."""

from .litellm_logger import PaceLogger, trace

__all__ = ["PaceLogger", "trace"]
