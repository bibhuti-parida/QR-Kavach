"""QR-Kavach: an explainable two-layer detector for UPI QR payment scams."""
from .rules import check_payload, classify, parse_upi
from .scorer import Result, analyze_file, analyze_image, analyze_text

__version__ = "1.0.0"
__all__ = ["analyze_file", "analyze_image", "analyze_text", "check_payload", "classify",
           "parse_upi", "Result"]
