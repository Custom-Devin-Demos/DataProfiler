"""Audit logging module for tracking security-relevant and business-critical actions."""

import json
import logging
import threading
from datetime import datetime, timezone
from typing import Any, Dict, Optional

_audit_logger: Optional[logging.Logger] = None
_audit_logger_lock = threading.Lock()


def get_audit_logger() -> logging.Logger:
    """
    Access the audit-specific logger.

    Returns a logger configured for audit events with JSON-formatted output.

    :return: Logger instance for audit events
    :rtype: logging.Logger
    """
    global _audit_logger

    if _audit_logger:
        return _audit_logger

    with _audit_logger_lock:
        if _audit_logger:
            return _audit_logger

        logger = logging.getLogger("DataProfiler.audit")
        logger.setLevel(logging.INFO)

        if not logger.handlers:
            stream_handler = logging.StreamHandler()
            stream_handler.setFormatter(logging.Formatter("%(message)s"))
            logger.addHandler(stream_handler)

        _audit_logger = logger
        return _audit_logger


def log_audit_event(
    actor: str,
    action: str,
    resource: str,
    outcome: str,
    metadata: Optional[Dict[str, Any]] = None,
) -> None:
    """
    Log an audit event with the standard schema.

    :param actor: User ID, session ID, module name, or "system" for automated actions
    :type actor: str
    :param action: Verb describing the operation (e.g., PROFILER_INIT, DATA_LOAD)
    :type action: str
    :param resource: What was affected (e.g., file:data.csv, profiler:structured)
    :type resource: str
    :param outcome: Result of the action - "success" or "failure"
    :type outcome: str
    :param metadata: Optional dictionary for additional context (keep minimal)
    :type metadata: Optional[Dict[str, Any]]
    :return: None
    """
    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "actor": actor,
        "action": action,
        "resource": resource,
        "outcome": outcome,
        "metadata": metadata or {},
    }
    get_audit_logger().info(json.dumps(event))
