"""

File: devices/services/rollback_service.py

Purpose:
    Configuration rollback service
    Provides one-click restoration to previous configurations

"""
from devices.models import Backup, Alert
from devices.controllers import cisco_controller
from devices.factory import backup_factory


class RollbackService:
    """Handle configuration rollback operations"""
    
    @staticmethod
    def rollback_to_backup(device, backup_id, user):
        """
        Restore device configuration from a backup
        Returns: dict with status and message
        """
        try:
            # Get the backup
            backup = Backup.objects.get(id=backup_id, device=device)
            
            # Read backup configuration
            if not backup.file:
                return {
                    'success': False,
                    'message': 'Backup file not found'
                }
            
            backup_config = backup.file.read().decode('utf-8')
            
            # Create a backup of current config before rollback
            current_config = cisco_controller.retrieve(device, 'show running-config')
            if isinstance(current_config, str):
                backup_factory.create_backup(
                    device, 
                    current_config, 
                    user, 
                    f'Auto-backup before rollback to v{backup.version}'
                )
            
            # Split configuration into commands
            config_lines = backup_config.split('\n')
            commands = [line.strip() for line in config_lines if line.strip() and not line.startswith('!')]
            
            # Apply configuration
            result = cisco_controller.configure(device, commands)
            
            if result is True:
                # Save configuration
                cisco_controller.save(user, device)
                
                # Create alert
                Alert.create_alert(
                    user,
                    device.name,
                    'Configuration',
                    f'Rolled back to version {backup.version}'
                )
                
                return {
                    'success': True,
                    'message': f'Successfully rolled back to version {backup.version}',
                    'backup_version': backup.version
                }
            else:
                return {
                    'success': False,
                    'message': f'Rollback failed: {str(result)}'
                }
                
        except Backup.DoesNotExist:
            return {
                'success': False,
                'message': 'Backup not found'
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Rollback error: {str(e)}'
            }
    
    @staticmethod
    def get_rollback_preview(device, backup_id):
        """
        Preview what will change if rollback is performed
        Returns: diff between current and backup config
        """
        from devices.services.diff_service import ConfigDiff
        
        try:
            backup = Backup.objects.get(id=backup_id, device=device)
            
            # Get current config
            current_config = cisco_controller.retrieve(device, 'show running-config')
            
            if not isinstance(current_config, str):
                return {
                    'success': False,
                    'message': 'Could not retrieve current configuration'
                }
            
            # Get backup config
            backup_config = backup.file.read().decode('utf-8') if backup.file else ''
            
            # Generate diff
            summary = ConfigDiff.get_change_summary(current_config, backup_config)
            unified_diff = ConfigDiff.get_diff_unified(
                current_config, 
                backup_config,
                'Current Configuration',
                f'Backup v{backup.version}'
            )
            
            return {
                'success': True,
                'backup': backup,
                'summary': summary,
                'diff': unified_diff,
                'warning': 'This will replace your current configuration'
            }
            
        except Backup.DoesNotExist:
            return {
                'success': False,
                'message': 'Backup not found'
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Preview error: {str(e)}'
            }
    
    @staticmethod
    def list_available_backups(device):
        """
        Get list of available backups for rollback
        Returns: queryset of backups ordered by date
        """
        return Backup.objects.filter(device=device).order_by('-created_at')[:10]


def perform_rollback(device, backup_id, user):
    """Convenience function to perform rollback"""
    return RollbackService.rollback_to_backup(device, backup_id, user)
