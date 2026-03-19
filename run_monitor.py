#!/usr/bin/env python3
"""
Continuous monitoring script that runs the field status check on an interval.
"""

import time
import argparse
from monitor import FieldStatusMonitor


def run_continuous(interval_minutes=15):
    """Run the monitor continuously at specified intervals."""
    monitor = FieldStatusMonitor()
    interval_seconds = interval_minutes * 60

    print(f"Starting continuous monitoring (checking every {interval_minutes} minutes)")
    print(f"Monitoring: Bond Park Field 5")
    print(f"Press Ctrl+C to stop\n")

    try:
        while True:
            monitor.check_status()
            print(f"Waiting {interval_minutes} minutes until next check...\n")
            time.sleep(interval_seconds)
    except KeyboardInterrupt:
        print("\n\nMonitoring stopped by user.")


def main():
    parser = argparse.ArgumentParser(
        description='Monitor Bond Park Field 5 status continuously'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=15,
        help='Check interval in minutes (default: 15)'
    )
    args = parser.parse_args()

    run_continuous(args.interval)


if __name__ == '__main__':
    main()
