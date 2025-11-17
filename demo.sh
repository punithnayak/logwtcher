#!/bin/bash
# Demo script to show the monitor in action

echo "=== Demo: OpenAI Status Monitor ==="
echo ""
echo "This demo shows how the monitor works:"
echo ""

# Reset cache to show all incidents
echo "1. First run - showing all recent incidents:"
echo "   $ python3 status_monitor.py --reset-cache"
echo "   $ python3 status_monitor.py"
echo ""
python3 status_monitor.py --reset-cache > /dev/null
python3 status_monitor.py | head -20

echo ""
echo "2. Second run - no new incidents:"
echo "   $ python3 status_monitor.py"
echo ""
python3 status_monitor.py

echo ""
echo "3. Continuous monitoring example (run with --continuous flag):"
echo "   $ python3 status_monitor.py --continuous --interval 30"
echo ""
echo "   This would check every 30 seconds and only show NEW incidents."
echo ""

echo "=== Demo Complete ==="
echo ""
echo "See README.md for full documentation!"
