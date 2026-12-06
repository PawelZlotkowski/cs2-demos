"""The Studio API, version 1: one router per docs group, all under ``PREFIX``.

A breaking change goes into a ``/v2`` router; the old route stays, marked ``deprecated=True``,
until the web no longer calls it (docs/handoff/16-DATA-CONTRACTS.md).
"""

PREFIX = "/v1"
