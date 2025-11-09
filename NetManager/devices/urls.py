"""

File: devices/urls.py

Purpose:
    This code contains the url paths for the devices application

"""

from django.urls import path
from .views import *
from django.contrib.auth.decorators import login_required


app_name = 'devices'
urlpatterns = [
    # /devices/
    path('', login_required(DeviceManager.as_view()), name='Device-Manager'),

    # /devices/device_id/
    path('<int:device_id>/', login_required(DeviceDetails.as_view()), name='Device-Details'),

    # /devices/device_id/interface/
    path('<int:device_id>/<path:interface>/', login_required(InterfaceDetails.as_view()), name='Interface-Details'),

    # /devices/device_id/manual-config/
    path('<int:device_id>/manual-config', login_required(DeviceConfig.as_view()), name='Device-Config'),

    # /devices/device_id/settings/
    path('settings/<int:device_id>/', login_required(DeviceSettings.as_view()), name='Device-Settings'),

    # Backup Management
    path('<int:device_id>/backups/', login_required(BackupListView.as_view()), name='Backup-List'),
    path('<int:device_id>/backups/create/', login_required(CreateBackupView.as_view()), name='Create-Backup'),
    path('<int:device_id>/backups/diff/', login_required(BackupDiffView.as_view()), name='Backup-Diff'),
    
    # Rollback
    path('<int:device_id>/rollback/<int:backup_id>/', login_required(RollbackView.as_view()), name='Rollback'),
    
    # Troubleshooting
    path('<int:device_id>/troubleshoot/', login_required(TroubleshootView.as_view()), name='Troubleshoot'),
    path('<int:device_id>/troubleshoot/solution/', login_required(GuidedSolutionView.as_view()), name='Guided-Solution'),
    path('<int:device_id>/troubleshoot/diagnose/', login_required(RunDiagnosticsView.as_view()), name='Run-Diagnostics'),
    
    # Validation
    path('<int:device_id>/validate/', login_required(ValidateConfigView.as_view()), name='Validate-Config'),
    path('<int:device_id>/apply-with-warnings/', login_required(ApplyWithWarningsView.as_view()), name='Apply-With-Warnings'),

]
