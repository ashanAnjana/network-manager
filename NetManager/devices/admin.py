from django.contrib import admin

from devices.models import (
    Device, Security, Alert, Backup, 
    UserRole, ValidationRule, TroubleshootRule
)

admin.site.register(Device)
admin.site.register(Alert)
admin.site.register(Security)
admin.site.register(Backup)
admin.site.register(UserRole)
admin.site.register(ValidationRule)
admin.site.register(TroubleshootRule)

