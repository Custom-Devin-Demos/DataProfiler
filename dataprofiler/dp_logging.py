"""Utility funcs allowing alteration of logging level/verbosity within dp lib."""

import json
import logging
import sys
import threading
from datetime import datetime, timezone

_dp_logger = None
_dp_logger_lock = threading.Lock()

_audit_logger = None
_audit_logger_lock = threading.Lock()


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


def get_audit_logger():
    """Access DataProfiler audit-specific logger."""
    global _audit_logger

    if _audit_logger:
        return _audit_logger

    _audit_logger_lock.acquire()

    try:
        logger = logging.getLogger("DataProfiler.audit")
        logger.setLevel(logging.INFO)
        logger.propagate = False

        stream_handler = logging.StreamHandler(stream=sys.stdout)
        stream_handler.setFormatter(
            logging.Formatter("%(levelname)s:%(name)s: %(message)s")
        )
        logger.addHandler(stream_handler)

        _audit_logger = logger
        return _audit_logger
    finally:
        _audit_logger_lock.release()


def log_audit_event(
    actor: str,
    action: str,
    resource: str,
    outcome: str,
    metadata: dict = None,
) -> None:
    """
    Log an audit event with structured JSON output.

    :param actor: who performed the action (e.g., "system", module name)
    :type actor: str
    :param action: verb describing the operation (e.g., "DATA_LOAD")
    :type action: str
    :param resource: what was affected (e.g., "file:data.csv")
    :type resource: str
    :param outcome: "success" or "failure"
    :type outcome: str
    :param metadata: optional dict for additional context
    :type metadata: dict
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
