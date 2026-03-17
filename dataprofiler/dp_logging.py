"""Utility funcs allowing alteration of logging level/verbosity within dp lib."""

import json
import logging
import sys
import threading
from datetime import datetime, timezone

_dp_logger = None
_dp_logger_lock = threading.Lock()


def get_logger():
    """Access DataProfiler-specific logger."""
    global _dp_logger

    # Return _logger if initialized
    if _dp_logger:
        return _dp_logger

    # Lock to prevent streaming from multiple threads simultaneously
    _dp_logger_lock.acquire()

    try:
        # Initialize specifically to DP logging
        logger = logging.getLogger("DataProfiler")
        logger.setLevel(logging.INFO)

        # Set formatting of logs
        stream_handler = logging.StreamHandler(stream=sys.stdout)
        stream_handler.setFormatter(
            logging.Formatter("%(levelname)s:%(name)s: %(message)s")
        )
        logger.addHandler(stream_handler)

        _dp_logger = logger
        return _dp_logger
    finally:
        # Unlock before returning
        _dp_logger_lock.release()


def set_verbosity(level):
    """
    Set verbosity level for DataProfiler logger.

    Must set it to one of the following values:
    [logging.NOTSET, logging.DEBUG, logging.INFO,
     logging.WARNING, logging.ERROR, logging.CRITICAL]

    :param level: Verbosity level from logging module
    :type level: int
    """
    get_logger().setLevel(level)


def get_child_logger(name):
    """
    Return logger for the given filepath.

    :param name: name of file in need of accessing child logger
    :type name: str
    :return: Logger instance for given file
    """
    return get_logger().getChild(name.replace("dataprofiler.", ""))


_audit_logger = logging.getLogger("audit")


def log_audit_event(actor, action, resource, outcome, metadata=None):
    """
    Log an audit event with a structured JSON payload.

    Records security-relevant and business-critical actions with a
    standardized schema for compliance and operational visibility.

    :param actor: entity performing the action (e.g., "system", module name)
    :type actor: str
    :param action: descriptive verb for the operation (e.g., "PROFILE_CREATE")
    :type action: str
    :param resource: the resource affected (e.g., "profiler:structured")
    :type resource: str
    :param outcome: result of the action: "success" or "failure"
    :type outcome: str
    :param metadata: additional context; must not contain sensitive data
        such as passwords, tokens, or PII
    :type metadata: dict, optional
    """
    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "actor": actor,
        "action": action,
        "resource": resource,
        "outcome": outcome,
        "metadata": metadata or {},
    }
    _audit_logger.info(json.dumps(event))
