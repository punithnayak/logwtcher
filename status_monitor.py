#!/usr/bin/env python3
"""
OpenAI Status Page Monitor

This script monitors the OpenAI status page for incidents and updates.
It uses an efficient event-based approach by checking the RSS feed and tracking
already-seen incidents to avoid duplicate notifications.

Architecture:
- Fetches the RSS feed from OpenAI status page
- Parses incidents and extracts affected components
- Maintains a local cache of seen incidents to detect new updates
- Can be extended to monitor 100+ status pages by adding more feed URLs
"""

import sys
import time
import json
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Set
import xml.etree.ElementTree as ET
from urllib.request import urlopen, Request
from urllib.error import URLError


class StatusMonitor:
    """Monitors status pages for incidents and updates."""
    
    def __init__(self, cache_file: str = ".status_cache.json"):
        """
        Initialize the status monitor.
        
        Args:
            cache_file: Path to file for caching seen incidents
        """
        self.cache_file = Path(cache_file)
        self.seen_incidents: Set[str] = self._load_cache()
        
    def _load_cache(self) -> Set[str]:
        """Load previously seen incident IDs from cache file."""
        if self.cache_file.exists():
            try:
                with open(self.cache_file, 'r') as f:
                    data = json.load(f)
                    return set(data.get('seen_incidents', []))
            except (json.JSONDecodeError, IOError) as e:
                print(f"Warning: Could not load cache file: {e}", file=sys.stderr)
        return set()
    
    def _save_cache(self):
        """Save seen incident IDs to cache file."""
        try:
            with open(self.cache_file, 'w') as f:
                json.dump({'seen_incidents': list(self.seen_incidents)}, f)
        except IOError as e:
            print(f"Warning: Could not save cache file: {e}", file=sys.stderr)
    
    def _fetch_rss_feed(self, url: str) -> str:
        """
        Fetch RSS feed content from URL.
        
        Args:
            url: RSS feed URL
            
        Returns:
            RSS feed XML content as string
            
        Raises:
            URLError: If network request fails
        """
        req = Request(url, headers={
            'User-Agent': 'OpenAI-Status-Monitor/1.0'
        })
        with urlopen(req, timeout=30) as response:
            return response.read().decode('utf-8')
    
    def _parse_rss_incident(self, item: ET.Element) -> Dict:
        """
        Parse an RSS item into an incident dictionary.
        
        Args:
            item: XML Element representing an RSS item
            
        Returns:
            Dictionary with incident details
        """
        # Extract basic fields
        title = item.find('title').text if item.find('title') is not None else "Unknown"
        link = item.find('link').text if item.find('link') is not None else ""
        guid = item.find('guid').text if item.find('guid') is not None else ""
        pub_date = item.find('pubDate').text if item.find('pubDate') is not None else ""
        
        # Extract description and parse components
        description = ""
        components = []
        
        desc_elem = item.find('description')
        if desc_elem is not None:
            description = desc_elem.text or ""
            # Extract affected components from description
            components = self._extract_components(description)
        
        # Parse status from description
        status = self._extract_status(description)
        
        return {
            'id': guid,
            'title': title,
            'link': link,
            'pub_date': pub_date,
            'status': status,
            'components': components,
            'description': description
        }
    
    def _extract_status(self, description: str) -> str:
        """Extract status from incident description."""
        if not description:
            return "Unknown"
        
        # Look for status patterns
        if "<b>Status: Resolved</b>" in description:
            return "Resolved"
        elif "<b>Status: " in description:
            start = description.find("<b>Status: ") + len("<b>Status: ")
            end = description.find("</b>", start)
            if end > start:
                return description[start:end]
        
        return "Unknown"
    
    def _extract_components(self, description: str) -> List[str]:
        """Extract affected component names from description."""
        components = []
        
        if "<b>Affected components</b>" not in description:
            return components
        
        # Find component list
        start = description.find("<b>Affected components</b>")
        list_start = description.find("<ul>", start)
        list_end = description.find("</ul>", list_start)
        
        if list_start == -1 or list_end == -1:
            return components
        
        # Extract list items
        component_section = description[list_start:list_end]
        items = component_section.split("<li>")
        
        for item in items[1:]:  # Skip first empty split
            # Extract text between <li> and </li>, removing status info
            end = item.find("</li>")
            if end != -1:
                component_text = item[:end]
                # Remove status like "(Operational)"
                component_name = component_text.split("(")[0].strip()
                if component_name:
                    components.append(component_name)
        
        return components
    
    def _format_timestamp(self) -> str:
        """Generate formatted timestamp for output."""
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def _print_incident(self, incident: Dict, is_new: bool = False):
        """
        Print incident details to console.
        
        Args:
            incident: Incident dictionary
            is_new: Whether this is a new incident (vs update)
        """
        marker = "NEW" if is_new else "UPDATE"
        timestamp = self._format_timestamp()
        
        print(f"[{timestamp}] {marker}: {incident['title']}")
        print(f"  Status: {incident['status']}")
        
        if incident['components']:
            print(f"  Affected Products/Services:")
            for component in incident['components']:
                print(f"    - {component}")
        else:
            print(f"  Affected Products/Services: Not specified")
        
        print(f"  Link: {incident['link']}")
        print()
    
    def check_openai_status(self, feed_url: str = "https://status.openai.com/history.rss"):
        """
        Check OpenAI status page for new incidents.
        
        Args:
            feed_url: URL of the RSS feed to monitor
        """
        try:
            # Fetch RSS feed
            rss_content = self._fetch_rss_feed(feed_url)
            
            # Parse XML
            root = ET.fromstring(rss_content)
            channel = root.find('channel')
            
            if channel is None:
                print(f"Error: Invalid RSS feed format", file=sys.stderr)
                return
            
            # Process each incident
            new_incidents = []
            
            for item in channel.findall('item'):
                incident = self._parse_rss_incident(item)
                
                # Check if this is a new incident
                if incident['id'] and incident['id'] not in self.seen_incidents:
                    new_incidents.append(incident)
                    self.seen_incidents.add(incident['id'])
            
            # Print new incidents (most recent first, which is RSS order)
            if new_incidents:
                for incident in new_incidents:
                    self._print_incident(incident, is_new=True)
                
                # Save updated cache
                self._save_cache()
            else:
                print(f"[{self._format_timestamp()}] No new incidents detected.")
        
        except URLError as e:
            print(f"Error: Failed to fetch status feed: {e}", file=sys.stderr)
        except ET.ParseError as e:
            print(f"Error: Failed to parse RSS feed: {e}", file=sys.stderr)
        except Exception as e:
            print(f"Error: Unexpected error: {e}", file=sys.stderr)
    
    def monitor_continuous(self, feed_url: str = "https://status.openai.com/history.rss", 
                          interval: int = 60):
        """
        Continuously monitor status page at regular intervals.
        
        Args:
            feed_url: URL of the RSS feed to monitor
            interval: Check interval in seconds
        """
        print(f"Starting continuous monitoring (checking every {interval} seconds)")
        print(f"Press Ctrl+C to stop\n")
        
        try:
            while True:
                self.check_openai_status(feed_url)
                time.sleep(interval)
        except KeyboardInterrupt:
            print(f"\n[{self._format_timestamp()}] Monitoring stopped by user.")


def main():
    """Main entry point for the status monitor."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Monitor OpenAI status page for incidents and updates",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Check once for new incidents
  python status_monitor.py
  
  # Continuously monitor (check every 60 seconds)
  python status_monitor.py --continuous
  
  # Continuous monitoring with custom interval
  python status_monitor.py --continuous --interval 30
  
  # Use custom cache file
  python status_monitor.py --cache-file /tmp/status_cache.json
        """
    )
    
    parser.add_argument(
        '--continuous', '-c',
        action='store_true',
        help='Continuously monitor for updates (default: check once)'
    )
    
    parser.add_argument(
        '--interval', '-i',
        type=int,
        default=60,
        help='Check interval in seconds for continuous monitoring (default: 60)'
    )
    
    parser.add_argument(
        '--cache-file',
        type=str,
        default='.status_cache.json',
        help='Path to cache file for tracking seen incidents (default: .status_cache.json)'
    )
    
    parser.add_argument(
        '--feed-url',
        type=str,
        default='https://status.openai.com/history.rss',
        help='RSS feed URL to monitor (default: OpenAI status page)'
    )
    
    parser.add_argument(
        '--reset-cache',
        action='store_true',
        help='Reset the cache (mark all incidents as unseen)'
    )
    
    args = parser.parse_args()
    
    # Handle cache reset
    if args.reset_cache:
        cache_path = Path(args.cache_file)
        if cache_path.exists():
            cache_path.unlink()
            print(f"Cache file deleted: {args.cache_file}")
        else:
            print(f"No cache file found at: {args.cache_file}")
        return
    
    # Create monitor
    monitor = StatusMonitor(cache_file=args.cache_file)
    
    # Run monitoring
    if args.continuous:
        monitor.monitor_continuous(feed_url=args.feed_url, interval=args.interval)
    else:
        monitor.check_openai_status(feed_url=args.feed_url)


if __name__ == '__main__':
    main()
