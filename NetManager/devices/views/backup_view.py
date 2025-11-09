"""

File: devices/views/backup_view.py

Purpose:
    Views for backup management, diff viewing, and rollback operations

"""
from django.views import View
from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from devices.models import Device, Backup
from devices.services import ConfigDiff, RollbackService
from devices.controllers import cisco_controller


@method_decorator(login_required, name='dispatch')
class BackupListView(View):
    """View all backups for a device"""
    template = 'backup_list.html'
    
    def get(self, request, device_id):
        device = Device.objects.get(id=device_id)
        backups = Backup.get_device_backups(device)
        
        args = {
            'device': device,
            'backups': backups
        }
        return render(request, self.template, args)


@method_decorator(login_required, name='dispatch')
class BackupDiffView(View):
    """Compare two backup versions"""
    template = 'backup_diff.html'
    
    def get(self, request, device_id):
        device = Device.objects.get(id=device_id)
        backup1_id = request.GET.get('backup1')
        backup2_id = request.GET.get('backup2')
        
        diff_result = None
        if backup1_id and backup2_id:
            diff_result = ConfigDiff.compare_backups(backup1_id, backup2_id)
        
        backups = Backup.get_device_backups(device)
        
        args = {
            'device': device,
            'backups': backups,
            'diff_result': diff_result
        }
        return render(request, self.template, args)


@method_decorator(login_required, name='dispatch')
class RollbackView(View):
    """Handle configuration rollback"""
    template = 'rollback.html'
    
    def get(self, request, device_id, backup_id):
        device = Device.objects.get(id=device_id)
        
        # Get rollback preview
        preview = RollbackService.get_rollback_preview(device, backup_id)
        
        args = {
            'device': device,
            'backup_id': backup_id,
            'preview': preview
        }
        return render(request, self.template, args)
    
    def post(self, request, device_id, backup_id):
        device = Device.objects.get(id=device_id)
        
        # Perform rollback
        result = RollbackService.rollback_to_backup(device, backup_id, request.user)
        
        if result['success']:
            messages.success(request, result['message'])
        else:
            messages.error(request, result['message'])
        
        return redirect('devices:Device-Details', device_id=device_id)


@method_decorator(login_required, name='dispatch')
class CreateBackupView(View):
    """Create a new backup"""
    
    def post(self, request, device_id):
        device = Device.objects.get(id=device_id)
        description = request.POST.get('description', 'Manual backup')
        
        try:
            result = cisco_controller.backup(request.user, device, description)
            messages.success(request, f'Backup created: {result}')
        except Exception as e:
            messages.error(request, f'Backup failed: {str(e)}')
        
        return redirect('devices:Backup-List', device_id=device_id)
