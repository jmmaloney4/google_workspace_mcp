# Design Document: Recurring Events Support for Google Calendar MCP Tools

**Version:** 1.0
**Author:** Design Analysis
**Date:** 2025-11-05
**Status:** Draft

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [Background & Context](#background--context)
3. [Requirements](#requirements)
4. [Current State Analysis](#current-state-analysis)
5. [Proposed Solution](#proposed-solution)
6. [API Changes](#api-changes)
7. [Implementation Details](#implementation-details)
8. [Examples & Use Cases](#examples--use-cases)
9. [Testing Strategy](#testing-strategy)
10. [Rollout Plan](#rollout-plan)
11. [Risks & Mitigations](#risks--mitigations)
12. [References](#references)

---

## Executive Summary

This design document proposes adding recurring event support to the Google Workspace MCP server's calendar tools. Currently, the server supports creating single events with comprehensive features (Google Meet integration, attachments, reminders, etc.), but lacks the ability to create recurring events.

**Key Changes:**
- Add `recurrence` parameter to `create_event()` function
- Add `recurrence` parameter to `modify_event()` function
- Implement RRULE validation helper function
- Update documentation with RRULE syntax and examples

**Impact:**
- Enables AI agents to create recurring meetings, tasks, and appointments
- Maintains backward compatibility (all changes are additive)
- Follows existing code patterns and validation approaches
- Minimal implementation complexity (leverages Google Calendar API's built-in support)

---

## Background & Context

### Problem Statement

AI agents using the Google Workspace MCP server can currently create one-time calendar events but cannot create recurring events such as:
- Weekly team meetings
- Daily standup reminders
- Monthly review sessions
- Annual holiday events
- Custom recurring patterns (e.g., "every Tuesday and Thursday")

This limitation reduces the utility of the MCP server for scheduling automation and agent-driven calendar management.

### Business Value

Adding recurring event support enables:
1. **Automation**: Agents can set up recurring schedules without manual intervention
2. **Productivity**: Users can request complex recurring patterns in natural language
3. **Completeness**: Brings the MCP server closer to feature parity with Google Calendar's full capabilities
4. **Use Cases**: Enables scheduling assistants, meeting coordinators, and task automation

### Technical Context

The Google Calendar API v3 already supports recurring events through the `recurrence` field, which accepts an array of strings following the iCalendar format (RFC 5545). This design leverages the existing API support rather than implementing custom recurrence logic.

---

## Requirements

### Functional Requirements

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-1 | Create events with daily recurrence patterns | Must Have |
| FR-2 | Create events with weekly recurrence patterns | Must Have |
| FR-3 | Create events with monthly recurrence patterns | Must Have |
| FR-4 | Create events with yearly recurrence patterns | Should Have |
| FR-5 | Support recurrence end conditions (COUNT and UNTIL) | Must Have |
| FR-6 | Support recurrence exclusion dates (EXDATE) | Should Have |
| FR-7 | Support complex patterns (e.g., "first Monday of each month") | Should Have |
| FR-8 | Modify recurrence rules of existing recurring events | Must Have |
| FR-9 | Validate RRULE syntax before API submission | Must Have |
| FR-10 | Provide clear error messages for invalid RRULE syntax | Must Have |

### Non-Functional Requirements

| ID | Requirement | Priority |
|----|-------------|----------|
| NFR-1 | Maintain backward compatibility with existing event creation | Must Have |
| NFR-2 | Follow existing code patterns and validation approaches | Must Have |
| NFR-3 | Comprehensive documentation with examples | Must Have |
| NFR-4 | Minimal performance impact | Should Have |
| NFR-5 | Clear logging for debugging recurrence issues | Should Have |

### Constraints

1. **RFC 5545 Compliance**: RRULE syntax must follow iCalendar specification
2. **Google API Limitations**: DTSTART and DTEND not allowed in recurrence field
3. **Timezone Requirement**: Recurring events must have a single timezone specified
4. **Mutually Exclusive**: Cannot use both COUNT and UNTIL in same RRULE
5. **Backward Compatibility**: Cannot break existing single-event functionality

---

## Current State Analysis

### Existing Calendar Tools

The `gcalendar/calendar_tools.py` module currently implements:

| Tool | Functionality | Supports Recurrence? |
|------|---------------|----------------------|
| `list_calendars()` | List accessible calendars | N/A |
| `get_events()` | Retrieve events with filtering | ✅ (reads recurring events) |
| `create_event()` | Create single events | ❌ No |
| `modify_event()` | Update existing events | ❌ No |
| `delete_event()` | Delete events | N/A |

**Current `create_event()` Parameters:**
```python
async def create_event(
    service,
    user_google_email: str,
    summary: str,
    start_time: str,
    end_time: str,
    calendar_id: str = "primary",
    description: Optional[str] = None,
    location: Optional[str] = None,
    attendees: Optional[List[str]] = None,
    timezone: Optional[str] = None,
    attachments: Optional[List[str]] = None,
    add_google_meet: bool = False,
    reminders: Optional[Union[str, List[Dict[str, Any]]]] = None,
    use_default_reminders: bool = True,
    transparency: Optional[str] = None,
) -> str:
```

### Existing Validation Patterns

The codebase already implements validation helpers:

1. **`_parse_reminders_json()`** (lines 28-84)
   - Validates reminder objects
   - Handles both string JSON and list inputs
   - Enforces constraints (max 5 reminders, valid methods, minute ranges)
   - Logs warnings for invalid data

2. **`_apply_transparency_if_valid()`** (lines 87-111)
   - Validates transparency values
   - Logs warnings for invalid inputs
   - Applies only valid values to event body

This pattern should be followed for recurrence validation.

---

## Proposed Solution

### Solution Overview

Add recurring event support by:

1. **Adding `recurrence` parameter** to `create_event()` and `modify_event()`
2. **Creating validation function** `_parse_recurrence_rules()` following existing patterns
3. **Updating event body construction** to include validated recurrence rules
4. **Enhancing documentation** with comprehensive RRULE examples

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    MCP Client Request                        │
│  "Create weekly team meeting every Monday at 10am"          │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│              create_event() Function                         │
│  - Extracts recurrence parameter                            │
│  - Calls _parse_recurrence_rules()                          │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│         _parse_recurrence_rules() Helper                     │
│  - Validates RRULE syntax                                   │
│  - Checks for FREQ parameter                                │
│  - Validates COUNT/UNTIL exclusivity                        │
│  - Returns validated rules array                            │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│            Event Body Construction                           │
│  event_body["recurrence"] = validated_rules                 │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│         Google Calendar API v3                              │
│  service.events().insert(body=event_body).execute()         │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│              Recurring Event Created                         │
│  Returns confirmation with event link                        │
└─────────────────────────────────────────────────────────────┘
```

---

## API Changes

### New Parameters

#### `create_event()` Function

**Added Parameter:**
```python
recurrence: Optional[List[str]] = None
```

**Type:** `Optional[List[str]]`
**Description:** Recurrence rules for repeating events following RFC 5545 iCalendar format.

**Accepted Values:**
- `RRULE:*` - Recurrence rule defining the repeat pattern
- `RDATE:*` - Additional specific occurrence dates
- `EXDATE:*` - Excluded dates from the recurrence pattern

**Example Values:**
```python
# Daily for 10 occurrences
recurrence=["RRULE:FREQ=DAILY;COUNT=10"]

# Weekly every Monday and Wednesday
recurrence=["RRULE:FREQ=WEEKLY;BYDAY=MO,WE"]

# Monthly on the 1st, excluding specific dates
recurrence=[
    "RRULE:FREQ=MONTHLY;BYMONTHDAY=1",
    "EXDATE:20250115T100000Z"
]
```

#### `modify_event()` Function

**Added Parameter:**
```python
recurrence: Optional[List[str]] = None
```

Same specification as `create_event()`, allows modifying or adding recurrence rules to existing events.

### Backward Compatibility

All changes are **backward compatible**:
- `recurrence` parameter is optional (defaults to `None`)
- Existing calls without `recurrence` parameter work unchanged
- Single events continue to function identically
- No breaking changes to function signatures or return types

---

## Implementation Details

### 1. New Validation Helper Function

**File:** `gcalendar/calendar_tools.py`
**Location:** After existing helper functions (around line 253)

```python
def _parse_recurrence_rules(
    recurrence_input: Optional[Union[str, List[str]]],
    function_name: str
) -> List[str]:
    """
    Parse and validate recurrence rules (RRULE format following RFC 5545).

    Args:
        recurrence_input: Single RRULE string or list of RRULE/EXDATE/RDATE strings
        function_name: Name of calling function for logging context

    Returns:
        List of validated recurrence rule strings

    Example:
        >>> _parse_recurrence_rules("RRULE:FREQ=DAILY;COUNT=10", "create_event")
        ["RRULE:FREQ=DAILY;COUNT=10"]

        >>> _parse_recurrence_rules([
        ...     "RRULE:FREQ=WEEKLY;BYDAY=MO,WE",
        ...     "EXDATE:20250115T100000Z"
        ... ], "create_event")
        ["RRULE:FREQ=WEEKLY;BYDAY=MO,WE", "EXDATE:20250115T100000Z"]
    """
    if not recurrence_input:
        return []

    # Handle both string and list inputs
    if isinstance(recurrence_input, str):
        rules = [recurrence_input]
    elif isinstance(recurrence_input, list):
        rules = recurrence_input
    else:
        logger.warning(
            f"[{function_name}] Recurrence must be a string or list, "
            f"got {type(recurrence_input).__name__}"
        )
        return []

    validated_rules = []
    for rule in rules:
        if not isinstance(rule, str):
            logger.warning(
                f"[{function_name}] Invalid recurrence rule (not a string): {rule}"
            )
            continue

        # Normalize whitespace
        rule = rule.strip()
        if not rule:
            continue

        # Basic validation - must start with RRULE:, RDATE:, or EXDATE:
        valid_prefixes = ['RRULE:', 'RDATE:', 'EXDATE:']
        if not any(rule.startswith(prefix) for prefix in valid_prefixes):
            logger.warning(
                f"[{function_name}] Invalid recurrence rule format "
                f"(must start with RRULE:, RDATE:, or EXDATE:): {rule}"
            )
            continue

        # If it's an RRULE, verify FREQ is present (required per RFC 5545)
        if rule.startswith('RRULE:'):
            if 'FREQ=' not in rule:
                logger.warning(
                    f"[{function_name}] RRULE missing required FREQ parameter: {rule}"
                )
                continue

            # Check for mutually exclusive COUNT and UNTIL
            if 'COUNT=' in rule and 'UNTIL=' in rule:
                logger.warning(
                    f"[{function_name}] RRULE cannot contain both COUNT and UNTIL: {rule}"
                )
                continue

            # Check for invalid DTSTART/DTEND (these belong in start/end fields)
            if 'DTSTART' in rule or 'DTEND' in rule:
                logger.warning(
                    f"[{function_name}] RRULE cannot contain DTSTART or DTEND "
                    f"(use start_time and end_time parameters instead): {rule}"
                )
                continue

        validated_rules.append(rule)

    return validated_rules
```

### 2. Update `create_event()` Function

**File:** `gcalendar/calendar_tools.py`
**Location:** Line 477 (function signature)

**Changes:**

**A) Add parameter to function signature:**
```python
@server.tool()
@handle_http_errors("create_event", service_type="calendar")
@require_google_service("calendar", "calendar_events")
async def create_event(
    service,
    user_google_email: str,
    summary: str,
    start_time: str,
    end_time: str,
    calendar_id: str = "primary",
    description: Optional[str] = None,
    location: Optional[str] = None,
    attendees: Optional[List[str]] = None,
    timezone: Optional[str] = None,
    attachments: Optional[List[str]] = None,
    add_google_meet: bool = False,
    reminders: Optional[Union[str, List[Dict[str, Any]]]] = None,
    use_default_reminders: bool = True,
    transparency: Optional[str] = None,
    recurrence: Optional[List[str]] = None,  # NEW PARAMETER
) -> str:
```

**B) Update docstring (after line 514):**
```python
"""
Creates a new event with optional recurring schedule.

Args:
    user_google_email (str): The user's Google email address. Required.
    summary (str): Event title.
    start_time (str): Start time (RFC3339, e.g., "2023-10-27T10:00:00-07:00" or "2023-10-27" for all-day).
    end_time (str): End time (RFC3339, e.g., "2023-10-27T11:00:00-07:00" or "2023-10-28" for all-day).
    calendar_id (str): Calendar ID (default: 'primary').
    description (Optional[str]): Event description.
    location (Optional[str]): Event location.
    attendees (Optional[List[str]]): Attendee email addresses.
    timezone (Optional[str]): Timezone (e.g., "America/New_York"). Required for recurring events.
    attachments (Optional[List[str]]): List of Google Drive file URLs or IDs to attach to the event.
    add_google_meet (bool): Whether to add a Google Meet video conference to the event. Defaults to False.
    reminders (Optional[Union[str, List[Dict[str, Any]]]]): JSON string or list of reminder objects.
    use_default_reminders (bool): Whether to use calendar's default reminders. Defaults to True.
    transparency (Optional[str]): Event transparency for busy/free status. "opaque" shows as Busy (default), "transparent" shows as Available/Free.
    recurrence (Optional[List[str]]): Recurrence rules for repeating events following RFC 5545 iCalendar format.
        Accepts RRULE, RDATE, and EXDATE strings. For recurring events, a single timezone must be specified.

        Examples:
        - Daily for 10 occurrences: ["RRULE:FREQ=DAILY;COUNT=10"]
        - Weekly on Monday and Wednesday: ["RRULE:FREQ=WEEKLY;BYDAY=MO,WE"]
        - Monthly on the 1st: ["RRULE:FREQ=MONTHLY;BYMONTHDAY=1"]
        - Every weekday until date: ["RRULE:FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR;UNTIL=20251231T235959Z"]
        - With exclusions: ["RRULE:FREQ=DAILY;COUNT=10", "EXDATE:20250115T100000Z"]

        Common RRULE components:
        - FREQ: Required. Values: DAILY, WEEKLY, MONTHLY, YEARLY
        - COUNT: Number of occurrences (mutually exclusive with UNTIL)
        - UNTIL: End date in RFC3339 format (mutually exclusive with COUNT)
        - INTERVAL: Interval between occurrences (e.g., INTERVAL=2 for every other)
        - BYDAY: Days of week (SU, MO, TU, WE, TH, FR, SA)
        - BYMONTHDAY: Day of month (1-31)
        - BYMONTH: Month number (1-12)
        - BYHOUR, BYMINUTE: Time components

        Note: Do NOT include DTSTART or DTEND in recurrence rules - use start_time and end_time parameters instead.

Returns:
    str: Confirmation message of the successful event creation with event link.
"""
```

**C) Add recurrence handling in event body construction (after line 566):**
```python
# Handle transparency validation
_apply_transparency_if_valid(event_body, transparency, "create_event")

# Handle recurrence rules - ADD THIS BLOCK
if recurrence is not None:
    validated_recurrence = _parse_recurrence_rules(recurrence, "create_event")
    if validated_recurrence:
        event_body["recurrence"] = validated_recurrence
        logger.info(
            f"[create_event] Added {len(validated_recurrence)} recurrence rule(s)"
        )

        # Validate timezone is specified for recurring events
        if not timezone:
            logger.warning(
                "[create_event] Recurring events should specify a timezone. "
                "Google Calendar may use default timezone."
            )
    else:
        logger.warning(
            "[create_event] Recurrence rules provided but validation failed. "
            "Creating single event instead."
        )

if add_google_meet:
    # ... existing code continues
```

### 3. Update `modify_event()` Function

**File:** `gcalendar/calendar_tools.py`
**Location:** Line 658 (function signature)

**Changes:**

**A) Add parameter to function signature:**
```python
@server.tool()
@handle_http_errors("modify_event", service_type="calendar")
@require_google_service("calendar", "calendar_events")
async def modify_event(
    service,
    user_google_email: str,
    event_id: str,
    calendar_id: str = "primary",
    summary: Optional[str] = None,
    start_time: Optional[str] = None,
    end_time: Optional[str] = None,
    description: Optional[str] = None,
    location: Optional[str] = None,
    attendees: Optional[List[str]] = None,
    timezone: Optional[str] = None,
    add_google_meet: Optional[bool] = None,
    reminders: Optional[Union[str, List[Dict[str, Any]]]] = None,
    use_default_reminders: Optional[bool] = None,
    transparency: Optional[str] = None,
    recurrence: Optional[List[str]] = None,  # NEW PARAMETER
) -> str:
```

**B) Update docstring:**
Add recurrence documentation similar to `create_event()`.

**C) Add recurrence handling (after line 756):**
```python
# Handle transparency validation
_apply_transparency_if_valid(event_body, transparency, "modify_event")

# Handle recurrence rules - ADD THIS BLOCK
if recurrence is not None:
    validated_recurrence = _parse_recurrence_rules(recurrence, "modify_event")
    if validated_recurrence:
        event_body["recurrence"] = validated_recurrence
        logger.info(
            f"[modify_event] Updated with {len(validated_recurrence)} recurrence rule(s)"
        )
    else:
        logger.warning(
            "[modify_event] Recurrence rules provided but validation failed. "
            "Recurrence will not be modified."
        )

if (timezone is not None and "start" not in event_body and "end" not in event_body):
    # ... existing code continues
```

### 4. Import Changes

No new imports required - all necessary modules already imported.

---

## Examples & Use Cases

### Basic Daily Recurrence

**Use Case:** Create a daily standup meeting for 10 days

```python
await create_event(
    user_google_email="user@example.com",
    summary="Daily Standup",
    start_time="2025-01-20T09:00:00Z",
    end_time="2025-01-20T09:15:00Z",
    timezone="America/New_York",
    recurrence=["RRULE:FREQ=DAILY;COUNT=10"]
)
```

**Result:** Event repeats daily for 10 occurrences starting Jan 20, 2025.

---

### Weekly on Specific Days

**Use Case:** Tuesday/Thursday team sync

```python
await create_event(
    user_google_email="user@example.com",
    summary="Team Sync",
    start_time="2025-01-21T14:00:00Z",
    end_time="2025-01-21T15:00:00Z",
    timezone="America/Los_Angeles",
    recurrence=["RRULE:FREQ=WEEKLY;BYDAY=TU,TH;UNTIL=20250630T235959Z"],
    add_google_meet=True
)
```

**Result:** Event repeats every Tuesday and Thursday until June 30, 2025, with Google Meet link.

---

### Monthly on Specific Day

**Use Case:** First Monday of each month

```python
await create_event(
    user_google_email="user@example.com",
    summary="Monthly Review",
    start_time="2025-02-03T10:00:00Z",
    end_time="2025-02-03T11:00:00Z",
    timezone="UTC",
    recurrence=["RRULE:FREQ=MONTHLY;BYDAY=1MO;COUNT=12"]
)
```

**Result:** Event repeats on the 1st Monday of each month for 12 months.

---

### Complex Pattern with Exclusions

**Use Case:** Every weekday except holidays

```python
await create_event(
    user_google_email="user@example.com",
    summary="Weekday Check-in",
    start_time="2025-01-20T08:00:00Z",
    end_time="2025-01-20T08:30:00Z",
    timezone="America/New_York",
    recurrence=[
        "RRULE:FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR;COUNT=60",
        "EXDATE:20250217T080000Z",  # Presidents Day
        "EXDATE:20250526T080000Z",  # Memorial Day
    ]
)
```

**Result:** Event repeats every weekday for 60 occurrences, excluding specified holidays.

---

### Every Other Week

**Use Case:** Biweekly sprint planning

```python
await create_event(
    user_google_email="user@example.com",
    summary="Sprint Planning",
    start_time="2025-01-20T13:00:00Z",
    end_time="2025-01-20T15:00:00Z",
    timezone="America/Chicago",
    recurrence=["RRULE:FREQ=WEEKLY;INTERVAL=2;BYDAY=MO;COUNT=26"],
    attendees=["team@example.com"],
    reminders=[{"method": "popup", "minutes": 60}]
)
```

**Result:** Event repeats every other Monday for 26 occurrences (1 year).

---

### Annual Event

**Use Case:** Company anniversary celebration

```python
await create_event(
    user_google_email="user@example.com",
    summary="Company Anniversary",
    start_time="2025-06-15T12:00:00Z",
    end_time="2025-06-15T17:00:00Z",
    timezone="America/New_York",
    location="Main Office",
    recurrence=["RRULE:FREQ=YEARLY;BYMONTH=6;BYMONTHDAY=15;COUNT=10"]
)
```

**Result:** Event repeats every June 15th for 10 years.

---

### RRULE Reference Table

| Pattern | RRULE Syntax | Description |
|---------|-------------|-------------|
| Every day for a week | `RRULE:FREQ=DAILY;COUNT=7` | Daily, 7 times |
| Every weekday | `RRULE:FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR` | Monday through Friday |
| Every Monday | `RRULE:FREQ=WEEKLY;BYDAY=MO` | Weekly on Monday |
| Every other week | `RRULE:FREQ=WEEKLY;INTERVAL=2` | Biweekly |
| 1st of every month | `RRULE:FREQ=MONTHLY;BYMONTHDAY=1` | Monthly on day 1 |
| 1st Monday of month | `RRULE:FREQ=MONTHLY;BYDAY=1MO` | Monthly on 1st Monday |
| Last Friday of month | `RRULE:FREQ=MONTHLY;BYDAY=-1FR` | Monthly on last Friday |
| Every 3 months | `RRULE:FREQ=MONTHLY;INTERVAL=3` | Quarterly |
| Every year on date | `RRULE:FREQ=YEARLY;BYMONTH=6;BYMONTHDAY=15` | Annual on June 15 |
| Until specific date | `RRULE:FREQ=DAILY;UNTIL=20251231T235959Z` | Daily until Dec 31, 2025 |

---

## Testing Strategy

### Unit Tests

**File:** `tests/test_calendar_recurrence.py` (new file)

```python
import pytest
from gcalendar.calendar_tools import _parse_recurrence_rules

class TestRecurrenceValidation:
    """Test recurrence rule validation"""

    def test_valid_daily_rrule(self):
        """Test valid daily recurrence rule"""
        result = _parse_recurrence_rules(
            "RRULE:FREQ=DAILY;COUNT=10",
            "test"
        )
        assert result == ["RRULE:FREQ=DAILY;COUNT=10"]

    def test_valid_weekly_rrule(self):
        """Test valid weekly recurrence rule"""
        result = _parse_recurrence_rules(
            "RRULE:FREQ=WEEKLY;BYDAY=MO,WE,FR",
            "test"
        )
        assert result == ["RRULE:FREQ=WEEKLY;BYDAY=MO,WE,FR"]

    def test_multiple_rules(self):
        """Test multiple recurrence rules including EXDATE"""
        rules = [
            "RRULE:FREQ=DAILY;COUNT=10",
            "EXDATE:20250115T100000Z"
        ]
        result = _parse_recurrence_rules(rules, "test")
        assert len(result) == 2
        assert result == rules

    def test_missing_freq(self):
        """Test RRULE without FREQ parameter (invalid)"""
        result = _parse_recurrence_rules(
            "RRULE:COUNT=10",
            "test"
        )
        assert result == []

    def test_count_and_until(self):
        """Test RRULE with both COUNT and UNTIL (invalid)"""
        result = _parse_recurrence_rules(
            "RRULE:FREQ=DAILY;COUNT=10;UNTIL=20251231T235959Z",
            "test"
        )
        assert result == []

    def test_invalid_prefix(self):
        """Test rule without valid prefix"""
        result = _parse_recurrence_rules(
            "INVALID:FREQ=DAILY",
            "test"
        )
        assert result == []

    def test_dtstart_in_rrule(self):
        """Test RRULE with DTSTART (invalid - should be in start_time)"""
        result = _parse_recurrence_rules(
            "RRULE:FREQ=DAILY;DTSTART=20250101T100000Z",
            "test"
        )
        assert result == []

    def test_empty_input(self):
        """Test empty recurrence input"""
        assert _parse_recurrence_rules(None, "test") == []
        assert _parse_recurrence_rules("", "test") == []
        assert _parse_recurrence_rules([], "test") == []

    def test_string_to_list_conversion(self):
        """Test single string converted to list"""
        result = _parse_recurrence_rules(
            "RRULE:FREQ=DAILY;COUNT=5",
            "test"
        )
        assert isinstance(result, list)
        assert len(result) == 1
```

### Integration Tests

**Test Scenarios:**

1. **Create Recurring Event**
   - Setup: Authenticated test user
   - Action: Create daily recurring event
   - Verify: Event created with correct recurrence
   - Verify: Multiple instances visible in calendar

2. **Modify Recurrence**
   - Setup: Existing recurring event
   - Action: Modify recurrence pattern
   - Verify: Recurrence updated correctly

3. **Invalid RRULE Handling**
   - Setup: Authenticated test user
   - Action: Attempt to create event with invalid RRULE
   - Verify: Helpful error message returned
   - Verify: Event not created

4. **Timezone Requirement**
   - Setup: Authenticated test user
   - Action: Create recurring event without timezone
   - Verify: Warning logged
   - Verify: Event created with default timezone

5. **Complex Patterns**
   - Setup: Authenticated test user
   - Action: Create event with RRULE + EXDATE
   - Verify: Exclusions honored in calendar

### Manual Testing Checklist

- [ ] Create daily recurring event (COUNT)
- [ ] Create daily recurring event (UNTIL)
- [ ] Create weekly recurring event (specific days)
- [ ] Create monthly recurring event (day of month)
- [ ] Create monthly recurring event (day of week)
- [ ] Create yearly recurring event
- [ ] Create event with EXDATE exclusions
- [ ] Modify existing event to add recurrence
- [ ] Modify recurrence pattern of recurring event
- [ ] Test with Google Meet integration
- [ ] Test with attachments
- [ ] Test with reminders
- [ ] Test with attendees
- [ ] Verify error handling for invalid RRULE
- [ ] Verify timezone warning when timezone not specified

---

## Rollout Plan

### Phase 1: Implementation (Week 1)

**Tasks:**
1. Implement `_parse_recurrence_rules()` helper function
2. Update `create_event()` function signature and body
3. Update `modify_event()` function signature and body
4. Add comprehensive docstring documentation
5. Code review and refinement

**Deliverable:** Working implementation ready for testing

### Phase 2: Testing (Week 1-2)

**Tasks:**
1. Write and execute unit tests
2. Perform integration testing
3. Manual testing across all use cases
4. Fix bugs and edge cases
5. Performance testing

**Deliverable:** Validated, bug-free implementation

### Phase 3: Documentation (Week 2)

**Tasks:**
1. Update README with recurring event examples
2. Add RRULE reference section
3. Update API documentation
4. Create user guide with common patterns
5. Add troubleshooting guide

**Deliverable:** Comprehensive documentation

### Phase 4: Release (Week 2-3)

**Tasks:**
1. Final code review
2. Version bump (minor version increment)
3. Update changelog
4. Release to PyPI
5. Update DXT installer package
6. Announce release

**Deliverable:** Public release with recurring event support

---

## Risks & Mitigations

### Risk 1: RRULE Complexity
**Description:** RRULE syntax is complex and may be difficult for users/agents to construct correctly.

**Impact:** Medium
**Probability:** High

**Mitigation:**
- Comprehensive documentation with examples
- Clear validation error messages
- Common pattern templates in documentation
- Helper tool for RRULE generation (future enhancement)

---

### Risk 2: Timezone Confusion
**Description:** Recurring events require consistent timezone specification, which may be confusing.

**Impact:** Medium
**Probability:** Medium

**Mitigation:**
- Clear documentation about timezone requirement
- Warning log when timezone not specified
- Validation to detect timezone-related issues
- Examples showing proper timezone usage

---

### Risk 3: Google API Quota Limits
**Description:** Recurring events with many instances may hit API quota limits.

**Impact:** Low
**Probability:** Low

**Mitigation:**
- Document quota considerations
- Recommend using COUNT judiciously
- Existing quota handling applies

---

### Risk 4: Breaking Changes
**Description:** Changes might inadvertently break existing functionality.

**Impact:** High
**Probability:** Low

**Mitigation:**
- Extensive testing of existing single-event functionality
- Optional parameter (no breaking API changes)
- Backward compatibility validation in tests
- Comprehensive code review

---

### Risk 5: Invalid RRULE Patterns
**Description:** Users may submit RFC-compliant but semantically invalid patterns.

**Impact:** Low
**Probability:** Medium

**Mitigation:**
- Basic validation catches common errors
- Google Calendar API performs final validation
- Clear error messages from API failures
- Logging for debugging

---

## References

### External Documentation

1. **Google Calendar API v3 - Events Reference**
   - https://developers.google.com/calendar/api/v3/reference/events
   - Official API documentation for the `recurrence` field

2. **RFC 5545 - iCalendar Specification**
   - https://datatracker.ietf.org/doc/html/rfc5545
   - Complete specification for RRULE syntax

3. **Google Calendar API - Recurring Events Guide**
   - https://developers.google.com/calendar/api/concepts/events-calendars
   - Best practices for working with recurring events

### Internal Documentation

1. **`gcalendar/calendar_tools.py`**
   - Existing calendar tool implementations
   - Validation patterns to follow

2. **`auth/service_decorator.py`**
   - Authentication and service injection patterns

3. **`core/utils.py`**
   - Error handling decorators

### Code Patterns

The implementation follows existing patterns in the codebase:

- **Validation helpers** follow the pattern of `_parse_reminders_json()`
- **Optional parameters** follow the pattern of `transparency` and `reminders`
- **Logging** follows existing logger usage patterns
- **Error handling** uses existing `@handle_http_errors` decorator

---

## Appendices

### Appendix A: RRULE Component Reference

| Component | Description | Example Values |
|-----------|-------------|----------------|
| FREQ | Frequency (required) | DAILY, WEEKLY, MONTHLY, YEARLY |
| COUNT | Number of occurrences | 10, 52, 365 |
| UNTIL | End date (RFC3339) | 20251231T235959Z |
| INTERVAL | Interval multiplier | 1, 2, 3 (default: 1) |
| BYDAY | Days of week | MO, TU, WE, TH, FR, SA, SU |
| BYMONTHDAY | Day of month | 1-31, -1 (last day) |
| BYMONTH | Month number | 1-12 |
| BYYEARDAY | Day of year | 1-366 |
| BYWEEKNO | Week of year | 1-53 |
| BYHOUR | Hour | 0-23 |
| BYMINUTE | Minute | 0-59 |
| BYSECOND | Second | 0-59 |
| BYSETPOS | Position selector | 1, -1 (first, last) |
| WKST | Week start day | MO, SU |

### Appendix B: Common RRULE Patterns

**Daily Patterns:**
```
Every day: RRULE:FREQ=DAILY
Every 2 days: RRULE:FREQ=DAILY;INTERVAL=2
Every weekday: RRULE:FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR
Next 30 days: RRULE:FREQ=DAILY;COUNT=30
```

**Weekly Patterns:**
```
Every week: RRULE:FREQ=WEEKLY
Every Monday: RRULE:FREQ=WEEKLY;BYDAY=MO
Every Mon/Wed/Fri: RRULE:FREQ=WEEKLY;BYDAY=MO,WE,FR
Every other week: RRULE:FREQ=WEEKLY;INTERVAL=2
```

**Monthly Patterns:**
```
Every month: RRULE:FREQ=MONTHLY
1st of month: RRULE:FREQ=MONTHLY;BYMONTHDAY=1
15th and 30th: RRULE:FREQ=MONTHLY;BYMONTHDAY=15,30
1st Monday: RRULE:FREQ=MONTHLY;BYDAY=1MO
Last Friday: RRULE:FREQ=MONTHLY;BYDAY=-1FR
Every 3 months: RRULE:FREQ=MONTHLY;INTERVAL=3
```

**Yearly Patterns:**
```
Every year: RRULE:FREQ=YEARLY
Every June 15: RRULE:FREQ=YEARLY;BYMONTH=6;BYMONTHDAY=15
Every July 4th: RRULE:FREQ=YEARLY;BYMONTH=7;BYMONTHDAY=4
```

### Appendix C: Validation Rules Summary

**Required Validations:**
1. ✅ RRULE must contain FREQ parameter
2. ✅ RRULE cannot contain both COUNT and UNTIL
3. ✅ RRULE cannot contain DTSTART or DTEND
4. ✅ Rule must start with RRULE:, RDATE:, or EXDATE:
5. ✅ Rule must be a string type
6. ✅ Timezone should be specified for recurring events (warning)

**Google API Validations:**
- Final syntax validation performed by Google Calendar API
- Semantic validation (e.g., valid dates) by API
- Invalid patterns return clear error messages

---

## Approval & Sign-off

| Role | Name | Approval Date | Signature |
|------|------|---------------|-----------|
| Technical Lead | | | |
| Product Owner | | | |
| QA Lead | | | |

---

**Document History:**

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2025-11-05 | Design Analysis | Initial design document |

---

**Next Steps:**

1. Review and approve design document
2. Create GitHub issue for implementation tracking
3. Begin Phase 1 implementation
4. Schedule design review meeting

---

*End of Design Document*
