"""
Quick setup script for NetManager enhancements
Run this after migrations to populate initial data
"""

import os
import sys
import django

# Setup Django environment
sys.path.append(os.path.join(os.path.dirname(__file__), 'NetManager'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NetManager.settings')
django.setup()

from devices.models import ValidationRule, TroubleshootRule
import json


def create_validation_rules():
    """Create default validation rules"""
    print("Creating validation rules...")
    
    rules = [
        {
            'rule_type': 'blacklist',
            'pattern': r'^no\s+ip\s+route\s+0\.0\.0\.0',
            'description': 'Removing default route is dangerous and may cause loss of connectivity',
            'severity': 'high'
        },
        {
            'rule_type': 'blacklist',
            'pattern': r'^no\s+interface\s+',
            'description': 'Removing interface configuration can break network connectivity',
            'severity': 'high'
        },
        {
            'rule_type': 'blacklist',
            'pattern': r'^erase\s+',
            'description': 'Erase commands will delete data permanently',
            'severity': 'high'
        },
        {
            'rule_type': 'blacklist',
            'pattern': r'^reload',
            'description': 'Reload without saving may lose configuration changes',
            'severity': 'high'
        },
        {
            'rule_type': 'warning',
            'pattern': r'^shutdown',
            'description': 'This will disable the interface',
            'severity': 'medium'
        },
        {
            'rule_type': 'warning',
            'pattern': r'^no\s+shutdown',
            'description': 'This will enable the interface',
            'severity': 'low'
        },
        {
            'rule_type': 'warning',
            'pattern': r'^no\s+ip\s+access-group',
            'description': 'Removing ACL from interface may affect security',
            'severity': 'medium'
        },
        {
            'rule_type': 'warning',
            'pattern': r'^no\s+access-list',
            'description': 'Deleting ACL may affect multiple interfaces',
            'severity': 'medium'
        },
    ]
    
    for rule_data in rules:
        rule, created = ValidationRule.objects.get_or_create(
            pattern=rule_data['pattern'],
            defaults=rule_data
        )
        if created:
            print(f"  ✓ Created: {rule_data['pattern']}")
        else:
            print(f"  - Exists: {rule_data['pattern']}")


def create_troubleshoot_rules():
    """Create default troubleshooting rules"""
    print("\nCreating troubleshooting rules...")
    
    rules = [
        {
            'symptom': 'Interface is down',
            'category': 'interface',
            'diagnostic_commands': json.dumps([
                'show ip interface brief',
                'show interface {interface}',
                'show controllers {interface}'
            ]),
            'possible_causes': json.dumps([
                'Interface is administratively shutdown',
                'No cable connected or cable fault',
                'Speed/duplex mismatch',
                'Hardware failure',
                'No IP address configured'
            ]),
            'suggested_fixes': json.dumps([
                'interface {interface}',
                'no shutdown',
                'Check physical cable connection',
                'Verify speed and duplex: show interface {interface}',
                'Configure IP: ip address {ip} {mask}'
            ]),
            'priority': 1
        },
        {
            'symptom': 'Cannot ping remote host',
            'category': 'connectivity',
            'diagnostic_commands': json.dumps([
                'ping {host}',
                'show ip route',
                'show ip interface brief',
                'show ip arp'
            ]),
            'possible_causes': json.dumps([
                'No route to destination network',
                'ACL blocking ICMP traffic',
                'Interface down on path',
                'Incorrect IP configuration',
                'ARP resolution failure'
            ]),
            'suggested_fixes': json.dumps([
                'Add route: ip route {network} {mask} {next-hop}',
                'Check ACLs: show ip access-lists',
                'Verify interface status',
                'Check IP addressing on both ends',
                'Clear ARP: clear arp-cache'
            ]),
            'priority': 2
        },
        {
            'symptom': 'Routing not working',
            'category': 'routing',
            'diagnostic_commands': json.dumps([
                'show ip route',
                'show ip protocols',
                'show running-config | section router',
                'show ip route summary'
            ]),
            'possible_causes': json.dumps([
                'Missing static route',
                'Routing protocol not configured',
                'Network statement missing in routing protocol',
                'Incorrect next-hop address',
                'Administrative distance issue'
            ]),
            'suggested_fixes': json.dumps([
                'Add static route: ip route {network} {mask} {next-hop}',
                'Configure routing protocol: router {protocol}',
                'Add network statement: network {network}',
                'Verify next-hop reachability',
                'Check routing protocol configuration'
            ]),
            'priority': 3
        },
        {
            'symptom': 'ACL blocking traffic',
            'category': 'acl',
            'diagnostic_commands': json.dumps([
                'show ip access-lists',
                'show ip interface {interface}',
                'show access-lists'
            ]),
            'possible_causes': json.dumps([
                'Implicit deny at end of ACL',
                'ACL entries in wrong order',
                'Wrong ACL applied to interface',
                'Missing permit statement',
                'ACL applied in wrong direction'
            ]),
            'suggested_fixes': json.dumps([
                'Add permit before deny: permit {protocol} {source} {dest}',
                'Reorder ACL entries (recreate ACL)',
                'Verify ACL direction: show ip interface {interface}',
                'Add explicit permit if needed',
                'Remove and reapply ACL correctly'
            ]),
            'priority': 4
        },
    ]
    
    for rule_data in rules:
        rule, created = TroubleshootRule.objects.get_or_create(
            symptom=rule_data['symptom'],
            defaults=rule_data
        )
        if created:
            print(f"  ✓ Created: {rule_data['symptom']}")
        else:
            print(f"  - Exists: {rule_data['symptom']}")


def main():
    print("=" * 60)
    print("NetManager Enhancement Setup")
    print("=" * 60)
    
    try:
        create_validation_rules()
        create_troubleshoot_rules()
        
        print("\n" + "=" * 60)
        print("✓ Setup completed successfully!")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Run: python manage.py runserver")
        print("2. Create user roles in Django admin")
        print("3. Test the new features")
        
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        print("Make sure you have run migrations first:")
        print("  python manage.py makemigrations")
        print("  python manage.py migrate")


if __name__ == '__main__':
    main()
