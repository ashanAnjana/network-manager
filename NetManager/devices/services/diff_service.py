"""

File: devices/services/diff_service.py

Purpose:
    Configuration diff service to compare backup versions
    Provides human-readable differences between configurations

"""
import difflib
from devices.models import Backup


class ConfigDiff:
    """Generate diffs between configuration versions"""
    
    @staticmethod
    def get_diff_html(old_config, new_config, old_label='Previous', new_label='Current'):
        """
        Generate HTML diff between two configurations
        Returns HTML with color-coded changes
        """
        old_lines = old_config.splitlines(keepends=True) if old_config else []
        new_lines = new_config.splitlines(keepends=True) if new_config else []
        
        diff = difflib.HtmlDiff(wrapcolumn=80)
        html_diff = diff.make_table(
            old_lines, 
            new_lines,
            fromdesc=old_label,
            todesc=new_label,
            context=True,
            numlines=3
        )
        
        return html_diff
    
    @staticmethod
    def get_diff_unified(old_config, new_config, old_label='Previous', new_label='Current'):
        """
        Generate unified diff (like git diff)
        Returns text-based diff
        """
        old_lines = old_config.splitlines(keepends=True) if old_config else []
        new_lines = new_config.splitlines(keepends=True) if new_config else []
        
        diff = difflib.unified_diff(
            old_lines,
            new_lines,
            fromfile=old_label,
            tofile=new_label,
            lineterm=''
        )
        
        return '\n'.join(diff)
    
    @staticmethod
    def get_change_summary(old_config, new_config):
        """
        Get summary of changes (additions, deletions, modifications)
        Returns dict with statistics
        """
        old_lines = set(old_config.splitlines()) if old_config else set()
        new_lines = set(new_config.splitlines()) if new_config else set()
        
        added = new_lines - old_lines
        removed = old_lines - new_lines
        unchanged = old_lines & new_lines
        
        return {
            'added': len(added),
            'removed': len(removed),
            'unchanged': len(unchanged),
            'total_changes': len(added) + len(removed),
            'added_lines': list(added)[:10],  # First 10 for preview
            'removed_lines': list(removed)[:10]
        }
    
    @staticmethod
    def compare_backups(backup1_id, backup2_id):
        """
        Compare two backup versions
        Returns diff and summary
        """
        try:
            backup1 = Backup.objects.get(id=backup1_id)
            backup2 = Backup.objects.get(id=backup2_id)
            
            # Read file contents
            config1 = backup1.file.read().decode('utf-8') if backup1.file else ''
            config2 = backup2.file.read().decode('utf-8') if backup2.file else ''
            
            label1 = f"Version {backup1.version} ({backup1.created_at.strftime('%Y-%m-%d %H:%M')})"
            label2 = f"Version {backup2.version} ({backup2.created_at.strftime('%Y-%m-%d %H:%M')})"
            
            return {
                'success': True,
                'html_diff': ConfigDiff.get_diff_html(config1, config2, label1, label2),
                'unified_diff': ConfigDiff.get_diff_unified(config1, config2, label1, label2),
                'summary': ConfigDiff.get_change_summary(config1, config2),
                'backup1': backup1,
                'backup2': backup2
            }
        except Backup.DoesNotExist:
            return {
                'success': False,
                'message': 'One or both backups not found'
            }
        except Exception as e:
            return {
                'success': False,
                'message': str(e)
            }
    
    @staticmethod
    def compare_with_current(device, backup_id):
        """
        Compare a backup with current device configuration
        Requires fetching current config from device
        """
        from devices.controllers import cisco_controller
        
        try:
            backup = Backup.objects.get(id=backup_id)
            backup_config = backup.file.read().decode('utf-8') if backup.file else ''
            
            # Get current config from device
            current_config = cisco_controller.retrieve(device, 'show running-config')
            
            if isinstance(current_config, str):
                label1 = f"Backup v{backup.version} ({backup.created_at.strftime('%Y-%m-%d %H:%M')})"
                label2 = "Current Configuration"
                
                return {
                    'html_diff': ConfigDiff.get_diff_html(backup_config, current_config, label1, label2),
                    'unified_diff': ConfigDiff.get_diff_unified(backup_config, current_config, label1, label2),
                    'summary': ConfigDiff.get_change_summary(backup_config, current_config),
                    'backup': backup
                }
            else:
                return {'error': 'Could not retrieve current configuration'}
        except Backup.DoesNotExist:
            return None


def get_backup_diff(backup1_id, backup2_id):
    """Convenience function to get diff between backups"""
    return ConfigDiff.compare_backups(backup1_id, backup2_id)
