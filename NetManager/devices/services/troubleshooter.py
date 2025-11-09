"""

File: devices/services/troubleshooter.py

Purpose:
    Rule-based troubleshooting service
    Provides guided diagnostics for common network issues

"""
import json
from devices.models import TroubleshootRule
from devices.controllers import cisco_controller


class NetworkTroubleshooter:
    """Diagnose and suggest fixes for common network issues"""
    
    # Built-in troubleshooting scenarios
    BUILTIN_RULES = [
        {
            'symptom': 'Interface is down',
            'category': 'interface',
            'diagnostic_commands': ['show ip interface brief', 'show interface {interface}'],
            'possible_causes': [
                'Interface is administratively shutdown',
                'No cable connected',
                'Speed/duplex mismatch',
                'Hardware failure'
            ],
            'suggested_fixes': [
                'interface {interface}',
                'no shutdown',
                'Check physical cable connection',
                'Verify speed and duplex settings'
            ]
        },
        {
            'symptom': 'Cannot ping remote host',
            'category': 'connectivity',
            'diagnostic_commands': ['ping {host}', 'show ip route', 'show ip interface brief'],
            'possible_causes': [
                'No route to destination',
                'ACL blocking traffic',
                'Interface down',
                'Incorrect IP configuration'
            ],
            'suggested_fixes': [
                'Check routing table: show ip route',
                'Verify ACLs: show ip access-lists',
                'Check interface status: show ip interface brief',
                'Verify IP addressing'
            ]
        },
        {
            'symptom': 'Routing not working',
            'category': 'routing',
            'diagnostic_commands': ['show ip route', 'show ip protocols', 'show running-config | section router'],
            'possible_causes': [
                'Missing static route',
                'Routing protocol not configured',
                'Network statement missing',
                'Incorrect next-hop address'
            ],
            'suggested_fixes': [
                'Add static route: ip route {network} {mask} {next-hop}',
                'Configure routing protocol',
                'Add network statement',
                'Verify next-hop reachability'
            ]
        },
        {
            'symptom': 'ACL blocking traffic',
            'category': 'acl',
            'diagnostic_commands': ['show ip access-lists', 'show ip interface {interface}'],
            'possible_causes': [
                'Implicit deny at end of ACL',
                'ACL order incorrect',
                'Wrong ACL applied to interface',
                'Missing permit statement'
            ],
            'suggested_fixes': [
                'Add permit statement before deny',
                'Reorder ACL entries',
                'Verify ACL direction (in/out)',
                'Add explicit permit any at end (if needed)'
            ]
        },
        {
            'symptom': 'DHCP not working',
            'category': 'dhcp',
            'diagnostic_commands': ['show ip dhcp binding', 'show ip dhcp pool', 'show running-config | section dhcp'],
            'possible_causes': [
                'DHCP pool exhausted',
                'DHCP service not enabled',
                'IP helper-address not configured',
                'Excluded addresses overlap with pool'
            ],
            'suggested_fixes': [
                'Expand DHCP pool range',
                'Enable DHCP: service dhcp',
                'Configure helper: ip helper-address {server}',
                'Review excluded addresses'
            ]
        }
    ]
    
    def __init__(self):
        self.load_rules()
    
    def load_rules(self):
        """Load troubleshooting rules from database and built-in"""
        # Load from database
        db_rules = TroubleshootRule.objects.all().order_by('priority')
        self.rules = []
        
        for rule in db_rules:
            self.rules.append({
                'symptom': rule.symptom,
                'category': rule.category,
                'diagnostic_commands': json.loads(rule.diagnostic_commands),
                'possible_causes': json.loads(rule.possible_causes),
                'suggested_fixes': json.loads(rule.suggested_fixes),
                'source': 'database'
            })
        
        # Add built-in rules
        for rule in self.BUILTIN_RULES:
            rule['source'] = 'builtin'
            self.rules.append(rule)
    
    def get_rules_by_category(self, category):
        """Get all rules for a specific category"""
        return [r for r in self.rules if r['category'] == category]
    
    def get_all_categories(self):
        """Get list of all categories"""
        categories = set(r['category'] for r in self.rules)
        return sorted(list(categories))
    
    def diagnose(self, device, symptom_keyword):
        """
        Find relevant troubleshooting rules based on symptom
        Returns matching rules
        """
        matches = []
        keyword_lower = symptom_keyword.lower()
        
        for rule in self.rules:
            if keyword_lower in rule['symptom'].lower() or keyword_lower in rule['category'].lower():
                matches.append(rule)
        
        return matches
    
    def run_diagnostics(self, device, rule_index=0):
        """
        Run diagnostic commands for a specific rule
        Returns command outputs
        """
        if rule_index >= len(self.rules):
            return None
        
        rule = self.rules[rule_index]
        results = []
        
        for cmd in rule['diagnostic_commands']:
            # Skip commands with placeholders
            if '{' in cmd:
                results.append({
                    'command': cmd,
                    'output': 'Placeholder command - requires parameter',
                    'status': 'skipped'
                })
                continue
            
            try:
                output = cisco_controller.retrieve(device, cmd)
                results.append({
                    'command': cmd,
                    'output': output,
                    'status': 'success'
                })
            except Exception as e:
                results.append({
                    'command': cmd,
                    'output': str(e),
                    'status': 'error'
                })
        
        return {
            'rule': rule,
            'diagnostic_results': results
        }
    
    def get_guided_solution(self, category, symptom=None):
        """
        Get step-by-step guided solution for a category/symptom
        """
        if symptom:
            rules = self.diagnose(None, symptom)
        else:
            rules = self.get_rules_by_category(category)
        
        if not rules:
            return None
        
        # Return the first matching rule with full details
        rule = rules[0]
        return {
            'symptom': rule['symptom'],
            'category': rule['category'],
            'steps': [
                {
                    'step': 1,
                    'title': 'Run Diagnostics',
                    'commands': rule['diagnostic_commands'],
                    'description': 'Execute these commands to gather information'
                },
                {
                    'step': 2,
                    'title': 'Identify Cause',
                    'causes': rule['possible_causes'],
                    'description': 'Check for these common issues'
                },
                {
                    'step': 3,
                    'title': 'Apply Fix',
                    'fixes': rule['suggested_fixes'],
                    'description': 'Try these solutions'
                }
            ],
            'all_matches': len(rules)
        }


def troubleshoot(device, symptom):
    """Convenience function to troubleshoot an issue"""
    ts = NetworkTroubleshooter()
    return ts.diagnose(device, symptom)
