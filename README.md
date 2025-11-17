# OpenAI Status Page Monitor

A lightweight Python application that automatically tracks and logs service updates from the OpenAI Status Page. Detects new incidents, outages, or degradation updates and prints them to the console.

## Features

- ✅ **Event-Based Architecture**: Uses RSS feed polling with intelligent caching to avoid duplicate notifications
- ✅ **Efficient Monitoring**: Only reports new incidents/updates since last check
- ✅ **No External Dependencies**: Uses only Python standard library (no pip install needed!)
- ✅ **Scalable Design**: Can easily extend to monitor 100+ status pages by adding more feed URLs
- ✅ **Continuous or One-Time Checks**: Run once or continuously monitor at configurable intervals
- ✅ **Detailed Incident Info**: Shows affected products/services, status, and incident links

## Requirements

- Python 3.7 or higher
- No external packages required!

## Quick Start

### One-Time Check

Check for new incidents once and exit:

```bash
python status_monitor.py
```

### Continuous Monitoring

Monitor continuously (checks every 60 seconds by default):

```bash
python status_monitor.py --continuous
```

Monitor with custom interval (e.g., every 30 seconds):

```bash
python status_monitor.py --continuous --interval 30
```

## Usage

```
usage: status_monitor.py [-h] [--continuous] [--interval INTERVAL]
                         [--cache-file CACHE_FILE] [--feed-url FEED_URL]
                         [--reset-cache]

Monitor OpenAI status page for incidents and updates

optional arguments:
  -h, --help            show this help message and exit
  --continuous, -c      Continuously monitor for updates (default: check once)
  --interval INTERVAL, -i INTERVAL
                        Check interval in seconds for continuous monitoring (default: 60)
  --cache-file CACHE_FILE
                        Path to cache file for tracking seen incidents (default: .status_cache.json)
  --feed-url FEED_URL   RSS feed URL to monitor (default: OpenAI status page)
  --reset-cache         Reset the cache (mark all incidents as unseen)
```

## Output Format

When a new incident is detected, the output looks like:

```
[2025-11-17 14:32:00] NEW: OpenAI API - Chat Completions
  Status: Degraded
  Affected Products/Services:
    - Chat Completions
    - Responses
  Link: https://status.openai.com//incidents/INCIDENT_ID
```

## How It Works

### Architecture

The application uses an **event-based approach** that's efficient and scalable:

1. **RSS Feed Polling**: Fetches the OpenAI status page RSS feed
2. **Smart Caching**: Maintains a local cache (`.status_cache.json`) of previously seen incident IDs
3. **Change Detection**: Only reports incidents that haven't been seen before
4. **Zero Duplication**: Each incident is reported exactly once

### Why This is Efficient

- **Minimal Network Usage**: RSS feeds are lightweight (~50KB for OpenAI)
- **Instant Detection**: New incidents appear in feed immediately when published
- **No Database Required**: Simple JSON file for state tracking
- **Stateful Operation**: Remembers what's been seen across restarts

### Scaling to 100+ Status Pages

The design easily scales to monitor multiple status pages:

```python
# Example: Monitor multiple providers
feeds = [
    "https://status.openai.com/history.rss",
    "https://status.anthropic.com/history.rss",
    "https://status.aws.amazon.com/rss/all.rss",
    # ... add more
]

for feed in feeds:
    monitor.check_status(feed)
```

Each feed would maintain its own cache, and you could run them in parallel for true event-based monitoring.

## Examples

### First Run

The first time you run the script, it will show all recent incidents:

```bash
$ python status_monitor.py

[2025-11-17 10:00:00] NEW: Batch API jobs stuck in finalizing state
  Status: Resolved
  Affected Products/Services:
    - Batch
  Link: https://status.openai.com//incidents/01KA22C8G0G4EZG5YEJ4FRTWRA

[2025-11-17 10:00:00] NEW: ChatGPT File Uploads Failing
  Status: Resolved
  Affected Products/Services:
    - File uploads
  Link: https://status.openai.com//incidents/01KA22ACNT50TDGYE1B9TJ86D2
```

### Subsequent Runs

On subsequent runs, only new incidents are shown:

```bash
$ python status_monitor.py

[2025-11-17 10:05:00] No new incidents detected.
```

### Reset Cache

To see all incidents again (useful for testing):

```bash
$ python status_monitor.py --reset-cache
Cache file deleted: .status_cache.json
```

## Advanced Usage

### Custom Cache Location

Store cache in a specific location:

```bash
python status_monitor.py --cache-file /tmp/openai_status_cache.json
```

### Monitor Different Status Pages

Monitor a different status page (must support RSS):

```bash
python status_monitor.py --feed-url https://status.anthropic.com/history.rss
```

### Run as Background Service

Use `nohup` to run continuously in the background:

```bash
nohup python status_monitor.py --continuous --interval 60 > status.log 2>&1 &
```

Or use `systemd` on Linux for proper service management.

## Project Structure

```
logwatcher/
├── status_monitor.py      # Main application script
├── requirements.txt       # Dependencies (none!)
├── README.md             # This file
└── .status_cache.json    # Auto-generated cache (gitignored)
```

## Technical Details

### RSS Feed Structure

OpenAI's status page provides:
- **RSS Feed**: `https://status.openai.com/history.rss`
- **JSON API**: `https://status.openai.com/api/v2/summary.json` (alternative)

The RSS feed includes:
- Incident title and description
- Publication date
- Affected components/services
- Current status (Investigating, Identified, Monitoring, Resolved)
- Unique incident ID (GUID)

### Cache Format

The cache file (`.status_cache.json`) stores seen incident IDs:

```json
{
  "seen_incidents": [
    "https://status.openai.com//incidents/01KA22C8G0G4EZG5YEJ4FRTWRA",
    "https://status.openai.com//incidents/01KA22ACNT50TDGYE1B9TJ86D2"
  ]
}
```

## Troubleshooting

### "Error: Failed to fetch status feed"

- Check your internet connection
- Verify the feed URL is accessible
- Check if you're behind a proxy/firewall

### "No new incidents detected" on first run

- This is normal if OpenAI has no recent incidents
- Use `--reset-cache` to see historical incidents

### Script not showing new incidents

- Verify the incident actually appears in the RSS feed
- Check cache file permissions
- Try `--reset-cache` to clear state

## License

MIT License - feel free to use and modify as needed.

## Contributing

This is a simple utility script. Feel free to enhance it with:
- Email/Slack/Discord notifications
- Database storage instead of JSON cache
- Web dashboard
- Multiple status page support
- Webhook integration
- Docker containerization

## Author

Created for efficient status page monitoring with minimal dependencies.
