"""
Test script for recurrence rule validation.

This script tests the _parse_recurrence_rules() validation function
to ensure it correctly validates RRULE, RDATE, and EXDATE strings.

Run with: python test_recurrence_validation.py
"""

import sys
import logging

# Configure logging to see validation warnings
logging.basicConfig(level=logging.WARNING, format='%(levelname)s: %(message)s')

# Import the validation function
from gcalendar.calendar_tools import _parse_recurrence_rules

def run_tests():
    """Run all validation tests."""
    tests_passed = 0
    tests_failed = 0

    # Test 1: Valid daily recurrence
    print("Test 1: Valid daily recurrence")
    result = _parse_recurrence_rules('RRULE:FREQ=DAILY;COUNT=10', 'test')
    if result == ['RRULE:FREQ=DAILY;COUNT=10']:
        print("  ✓ PASSED\n")
        tests_passed += 1
    else:
        print(f"  ✗ FAILED: Expected ['RRULE:FREQ=DAILY;COUNT=10'], got {result}\n")
        tests_failed += 1

    # Test 2: Valid weekly recurrence with BYDAY
    print("Test 2: Valid weekly recurrence with BYDAY")
    result = _parse_recurrence_rules('RRULE:FREQ=WEEKLY;BYDAY=MO,WE,FR', 'test')
    if result == ['RRULE:FREQ=WEEKLY;BYDAY=MO,WE,FR']:
        print("  ✓ PASSED\n")
        tests_passed += 1
    else:
        print(f"  ✗ FAILED: Expected ['RRULE:FREQ=WEEKLY;BYDAY=MO,WE,FR'], got {result}\n")
        tests_failed += 1

    # Test 3: Valid monthly recurrence
    print("Test 3: Valid monthly recurrence")
    result = _parse_recurrence_rules('RRULE:FREQ=MONTHLY;BYMONTHDAY=1', 'test')
    if result == ['RRULE:FREQ=MONTHLY;BYMONTHDAY=1']:
        print("  ✓ PASSED\n")
        tests_passed += 1
    else:
        print(f"  ✗ FAILED: Expected ['RRULE:FREQ=MONTHLY;BYMONTHDAY=1'], got {result}\n")
        tests_failed += 1

    # Test 4: Valid yearly recurrence
    print("Test 4: Valid yearly recurrence")
    result = _parse_recurrence_rules('RRULE:FREQ=YEARLY;BYMONTH=6;BYMONTHDAY=15', 'test')
    if result == ['RRULE:FREQ=YEARLY;BYMONTH=6;BYMONTHDAY=15']:
        print("  ✓ PASSED\n")
        tests_passed += 1
    else:
        print(f"  ✗ FAILED: Expected ['RRULE:FREQ=YEARLY;BYMONTH=6;BYMONTHDAY=15'], got {result}\n")
        tests_failed += 1

    # Test 5: Multiple rules with EXDATE
    print("Test 5: Multiple rules with EXDATE")
    result = _parse_recurrence_rules(
        ['RRULE:FREQ=DAILY;COUNT=10', 'EXDATE:20250115T100000Z'],
        'test'
    )
    if result == ['RRULE:FREQ=DAILY;COUNT=10', 'EXDATE:20250115T100000Z']:
        print("  ✓ PASSED\n")
        tests_passed += 1
    else:
        print(f"  ✗ FAILED: Expected 2 rules, got {result}\n")
        tests_failed += 1

    # Test 6: RDATE (additional occurrence)
    print("Test 6: RDATE for additional occurrence")
    result = _parse_recurrence_rules('RDATE:20250120T100000Z', 'test')
    if result == ['RDATE:20250120T100000Z']:
        print("  ✓ PASSED\n")
        tests_passed += 1
    else:
        print(f"  ✗ FAILED: Expected ['RDATE:20250120T100000Z'], got {result}\n")
        tests_failed += 1

    # Test 7: Invalid - missing FREQ
    print("Test 7: Invalid RRULE missing FREQ (should reject)")
    result = _parse_recurrence_rules('RRULE:COUNT=10', 'test')
    if result == []:
        print("  ✓ PASSED (correctly rejected)\n")
        tests_passed += 1
    else:
        print(f"  ✗ FAILED: Should reject invalid RRULE, got {result}\n")
        tests_failed += 1

    # Test 8: Invalid - both COUNT and UNTIL
    print("Test 8: Invalid RRULE with both COUNT and UNTIL (should reject)")
    result = _parse_recurrence_rules(
        'RRULE:FREQ=DAILY;COUNT=10;UNTIL=20251231T235959Z',
        'test'
    )
    if result == []:
        print("  ✓ PASSED (correctly rejected)\n")
        tests_passed += 1
    else:
        print(f"  ✗ FAILED: Should reject COUNT+UNTIL, got {result}\n")
        tests_failed += 1

    # Test 9: Invalid - DTSTART in RRULE
    print("Test 9: Invalid RRULE with DTSTART (should reject)")
    result = _parse_recurrence_rules(
        'RRULE:FREQ=DAILY;DTSTART=20250101T100000Z',
        'test'
    )
    if result == []:
        print("  ✓ PASSED (correctly rejected)\n")
        tests_passed += 1
    else:
        print(f"  ✗ FAILED: Should reject DTSTART in rule, got {result}\n")
        tests_failed += 1

    # Test 10: Invalid - DTEND in RRULE
    print("Test 10: Invalid RRULE with DTEND (should reject)")
    result = _parse_recurrence_rules(
        'RRULE:FREQ=DAILY;COUNT=5;DTEND=20250105T100000Z',
        'test'
    )
    if result == []:
        print("  ✓ PASSED (correctly rejected)\n")
        tests_passed += 1
    else:
        print(f"  ✗ FAILED: Should reject DTEND in rule, got {result}\n")
        tests_failed += 1

    # Test 11: Invalid prefix
    print("Test 11: Invalid prefix (should reject)")
    result = _parse_recurrence_rules('INVALID:FREQ=DAILY', 'test')
    if result == []:
        print("  ✓ PASSED (correctly rejected)\n")
        tests_passed += 1
    else:
        print(f"  ✗ FAILED: Should reject invalid prefix, got {result}\n")
        tests_failed += 1

    # Test 12: Empty input
    print("Test 12: Empty/None input")
    result = _parse_recurrence_rules(None, 'test')
    if result == []:
        print("  ✓ PASSED\n")
        tests_passed += 1
    else:
        print(f"  ✗ FAILED: Expected empty list, got {result}\n")
        tests_failed += 1

    # Test 13: List input
    print("Test 13: List input with multiple valid rules")
    result = _parse_recurrence_rules(
        ['RRULE:FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR'],
        'test'
    )
    if result == ['RRULE:FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR']:
        print("  ✓ PASSED\n")
        tests_passed += 1
    else:
        print(f"  ✗ FAILED: Expected weekday rule, got {result}\n")
        tests_failed += 1

    # Test 14: Complex pattern with UNTIL
    print("Test 14: Complex pattern with UNTIL")
    result = _parse_recurrence_rules(
        'RRULE:FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR;UNTIL=20251231T235959Z',
        'test'
    )
    if result == ['RRULE:FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR;UNTIL=20251231T235959Z']:
        print("  ✓ PASSED\n")
        tests_passed += 1
    else:
        print(f"  ✗ FAILED: Expected complex UNTIL rule, got {result}\n")
        tests_failed += 1

    # Test 15: Interval specification
    print("Test 15: Biweekly recurrence with INTERVAL")
    result = _parse_recurrence_rules(
        'RRULE:FREQ=WEEKLY;INTERVAL=2;BYDAY=MO',
        'test'
    )
    if result == ['RRULE:FREQ=WEEKLY;INTERVAL=2;BYDAY=MO']:
        print("  ✓ PASSED\n")
        tests_passed += 1
    else:
        print(f"  ✗ FAILED: Expected biweekly rule, got {result}\n")
        tests_failed += 1

    # Summary
    print("=" * 60)
    print(f"Test Results: {tests_passed} passed, {tests_failed} failed")
    print("=" * 60)

    if tests_failed == 0:
        print("✅ All tests passed!")
        return 0
    else:
        print(f"❌ {tests_failed} test(s) failed")
        return 1


if __name__ == "__main__":
    sys.exit(run_tests())
