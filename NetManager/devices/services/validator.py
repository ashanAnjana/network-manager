"""

File: devices/services/validator.py

Purpose:
    Pre-change validation service to check commands before execution
    Implements simple blacklist and warning system

"""
import re
from devices.models import ValidationRule


class ConfigValidator:
    """Validates configuration commands before deployment"""
    
    # Default dangerous commands (can be overridden by database rules)
    DEFAULT_BLACKLIST = [
        r'^no\s+ip\s+route\s+0\.0\.0\.0',  # Removing default route
        r'^no\s+interface\s+',  # Removing interface
        r'^erase\s+',  # Erase commands
        r'^reload',  # Reload without save
        r'^format\s+',  # Format commands
    ]
    
    DEFAULT_WARNINGS = [
        r'^shutdown',  # Shutting down interface
        r'^no\s+shutdown',  # Enabling interface
        r'^no\s+ip\s+access-group',  # Removing ACL
        r'^no\s+access-list',  # Deleting ACL
    ]
    
    def __init__(self):
        self.load_rules()
    
    def load_rules(self):
        """Load validation rules from database"""
        self.blacklist_rules = list(ValidationRule.objects.filter(
            rule_type='blacklist', 
            is_active=True
        ))
        self.warning_rules = list(ValidationRule.objects.filter(
            rule_type='warning', 
            is_active=True
        ))
    
    def validate_command(self, command):
        """
        Validate a single command
        Returns: dict with 'status', 'message', 'severity'
        """
        command = command.strip().lower()
        
        if not command:
            return {'status': 'ok', 'message': 'Empty command', 'severity': 'info'}
        
        # Check blacklist (database rules)
        for rule in self.blacklist_rules:
            if re.search(rule.pattern.lower(), command):
                return {
                    'status': 'blocked',
                    'message': f"BLOCKED: {rule.description}",
                    'severity': 'high',
                    'rule': rule.pattern
                }
        
        # Check default blacklist
        for pattern in self.DEFAULT_BLACKLIST:
            if re.search(pattern, command):
                return {
                    'status': 'blocked',
                    'message': f"BLOCKED: Dangerous command detected - {pattern}",
                    'severity': 'high',
                    'rule': pattern
                }
        
        # Check warnings (database rules)
        for rule in self.warning_rules:
            if re.search(rule.pattern.lower(), command):
                return {
                    'status': 'warning',
                    'message': f"WARNING: {rule.description}",
                    'severity': rule.severity,
                    'rule': rule.pattern
                }
        
        # Check default warnings
        for pattern in self.DEFAULT_WARNINGS:
            if re.search(pattern, command):
                return {
                    'status': 'warning',
                    'message': f"WARNING: This command may affect connectivity - {pattern}",
                    'severity': 'medium',
                    'rule': pattern
                }
        
        return {'status': 'ok', 'message': 'Command validated', 'severity': 'info'}
    
    def validate_commands(self, commands):
        """
        Validate multiple commands
        Returns: dict with overall status and list of issues
        """
        if isinstance(commands, str):
            commands = commands.split('\n')
        
        results = []
        has_blocked = False
        has_warnings = False
        
        for i, cmd in enumerate(commands, 1):
            result = self.validate_command(cmd)
            if result['status'] != 'ok':
                result['line'] = i
                result['command'] = cmd.strip()
                results.append(result)
                
                if result['status'] == 'blocked':
                    has_blocked = True
                elif result['status'] == 'warning':
                    has_warnings = True
        
        overall_status = 'blocked' if has_blocked else ('warning' if has_warnings else 'ok')
        
        return {
            'status': overall_status,
            'issues': results,
            'total_commands': len(commands),
            'blocked_count': sum(1 for r in results if r['status'] == 'blocked'),
            'warning_count': sum(1 for r in results if r['status'] == 'warning')
        }


def validate_configuration(commands):
    """Convenience function to validate commands"""
    validator = ConfigValidator()
    return validator.validate_commands(commands)
