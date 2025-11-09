"""

File: devices/factory/backup_factory.py

Purpose:
    This code generates backup files for device configuration
    and saves in the database with version control

"""
from devices.models import Backup


def create_backup(device, backup_content, user, description='Manual backup'):
    """Create a new versioned backup for a device"""
    # Create new backup version
    backup = Backup.create_backup_version(device, user, description)
    
    # Save the configuration file
    filename = f"{device.name}_v{backup.version}_backup.txt"
    backup.set_backup(filename, backup_content)
    
    # Keep only last 10 backups per device
    cleanup_old_backups(device, keep_count=10)
    
    return backup


def cleanup_old_backups(device, keep_count=10):
    """Remove old backups, keeping only the most recent ones"""
    backups = Backup.objects.filter(device=device).order_by('-created_at')
    if backups.count() > keep_count:
        old_backups = backups[keep_count:]
        for backup in old_backups:
            backup.delete_backup_file()

