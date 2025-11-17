#!/usr/bin/env python3
"""
Multi-Provider Status Monitor Example

This example demonstrates how to scale the status monitor to track
multiple status pages simultaneously (OpenAI, Anthropic, AWS, etc.)

Usage:
    python multi_monitor_example.py
"""

from status_monitor import StatusMonitor
import time


def monitor_multiple_providers():
    """
    Monitor multiple status pages in a single script.
    Each provider gets its own cache file to track incidents independently.
    """
    
    # Define status pages to monitor
    providers = [
        {
            'name': 'OpenAI',
            'feed_url': 'https://status.openai.com/history.rss',
            'cache_file': '.cache_openai.json'
        },
        # Add more providers here - examples (URLs may need verification):
        # {
        #     'name': 'Anthropic',
        #     'feed_url': 'https://status.anthropic.com/history.rss',
        #     'cache_file': '.cache_anthropic.json'
        # },
        # {
        #     'name': 'Cohere',
        #     'feed_url': 'https://status.cohere.com/history.rss',
        #     'cache_file': '.cache_cohere.json'
        # },
        # {
        #     'name': 'HuggingFace',
        #     'feed_url': 'https://status.huggingface.co/history.rss',
        #     'cache_file': '.cache_huggingface.json'
        # },
    ]
    
    print(f"Monitoring {len(providers)} provider(s)...")
    print("=" * 60)
    
    # Create a monitor for each provider
    monitors = {}
    for provider in providers:
        monitors[provider['name']] = StatusMonitor(
            cache_file=provider['cache_file']
        )
    
    # Check all providers
    for provider in providers:
        print(f"\n--- Checking {provider['name']} ---")
        monitor = monitors[provider['name']]
        monitor.check_openai_status(feed_url=provider['feed_url'])
    
    print("\n" + "=" * 60)
    print("Check complete!")


def monitor_multiple_continuous(interval=60):
    """
    Continuously monitor multiple providers.
    
    Args:
        interval: Check interval in seconds
    """
    print(f"Starting continuous monitoring (interval: {interval}s)")
    print("Press Ctrl+C to stop\n")
    
    try:
        while True:
            monitor_multiple_providers()
            print(f"\nNext check in {interval} seconds...")
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\n\nMonitoring stopped by user.")


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Monitor multiple status pages simultaneously'
    )
    parser.add_argument(
        '--continuous', '-c',
        action='store_true',
        help='Continuously monitor for updates'
    )
    parser.add_argument(
        '--interval', '-i',
        type=int,
        default=60,
        help='Check interval in seconds (default: 60)'
    )
    
    args = parser.parse_args()
    
    if args.continuous:
        monitor_multiple_continuous(interval=args.interval)
    else:
        monitor_multiple_providers()
