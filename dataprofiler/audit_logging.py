"""Audit logging for security-relevant and business-critical actions."""

import json
import logging
from datetime import datetime, timezone

_audit_logger = logging.getLogger("DataProfiler.audit")


def log_audit_event(
    actor: str,
    action: str,
    resource: str,
    outcome: str,
    metadata: dict = None,
) -> None:
    """
    Log an audit event with a structured JSON payload.

    :param actor: The user or system component performing the action.
    :type actor: str
    :param action: A verb describing the operation (e.g., PROFILE_CREATED).
    :type action: str
    :param resource: What was affected (e.g., profile:structured).
    :type resource: str
    :param outcome: Either "success" or "failure".
    :type outcome: str
    :param metadata: Additional context for the event.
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
