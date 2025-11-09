"""

File: devices/forms.py

Purpose:
    This code defines the models for the devices application.
    These are stored in the sqlite3 database

"""
from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone
from django.core.files.base import ContentFile, File


# network device
class Device(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=250, null=False)
    type = models.CharField(max_length=250, null=False)
    host = models.CharField(max_length=250, null=False)
    vendor = models.CharField(max_length=250, null=False)
    location = models.CharField(max_length=250, default='Not Specified')
    contact = models.CharField(max_length=250, default='Not Specified')
    status = models.BooleanField(default=False, editable=False)

    def __str__(self):
        # device pk + name
        title = str(self.id) + ' - ' + self.name
        return title

    def get_device(self):
        device = Device.objects.get(id=self)
        return device


# devices login credentials
class Security(models.Model):
    id = models.AutoField(primary_key=True)
    device = models.ForeignKey(Device, on_delete=models.CASCADE)
    username = models.CharField(max_length=250, blank=True, null=True)
    password = models.CharField(max_length=250, blank=True, null=True)
    secret = models.CharField(max_length=250, blank=True, null=True)

    def __str__(self):
        # device pk + device name
        title = str(self.device.id) + ' - ' + self.device.name
        return title

    # create empty security object - database placeholder
    def create_blank_security(self):
        s = Security.objects.create(device_id=self.id)
        s.save()

    # get device object
    def get_device_security(self):
        security = Security.objects.get(device=self)
        return security

    # get devices username
    def get_username(self):
        username = Security.objects.filter(device=self.id).get().username
        return username

    # get devices password
    def get_password(self):
        password = Security.objects.filter(device=self.id).get().password
        return password

    # get devices secret
    def get_secret(self):
        secret = Security.objects.filter(device=self.id).get().secret
        return secret


# audit log alerts
class Alert(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    device = models.CharField(max_length=250, null=False)
    type = models.CharField(max_length=250, null=False)
    description = models.CharField(max_length=250, null=False)
    date = models.DateField(default=timezone.now().date())
    time = models.TimeField(default=timezone.now().time())

    def __str__(self):
        # alert pk + device name
        title = 'Alert: ' + str(self.id) + ': ' + self.device
        return title

    def create_alert(self, device, type, description):
        a = Alert.objects.create(user=self, device=device, type=type, description=description)
        a.save()


class Backup(models.Model):
    id = models.AutoField(primary_key=True)
    device = models.ForeignKey(Device, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    file = models.FileField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    description = models.CharField(max_length=500, blank=True, null=True)
    version = models.IntegerField(default=1)

    class Meta:
        ordering = ['-created_at']  # Most recent first

    def __str__(self):
        # device pk + device name + version
        title = f"{self.device.id} - {self.device.name} v{self.version}"
        return title

    # create new backup version
    @staticmethod
    def create_backup_version(device, user, description='Manual backup'):
        # Get the latest version number
        latest = Backup.objects.filter(device=device).order_by('-version').first()
        next_version = (latest.version + 1) if latest else 1
        
        # Create new backup entry
        backup = Backup.objects.create(
            device=device, 
            user=user, 
            version=next_version,
            description=description
        )
        return backup

    def set_backup(self, name, file):
        self.file.save(name, ContentFile(file))

    # get all backups for a device
    @staticmethod
    def get_device_backups(device):
        return Backup.objects.filter(device=device).order_by('-created_at')

    # get latest backup
    @staticmethod
    def get_latest_backup(device):
        return Backup.objects.filter(device=device).order_by('-created_at').first()

    def delete_backup_file(self):
        if self.file:
            self.file.delete()
        self.delete()


# User roles for RBAC
class UserRole(models.Model):
    ROLE_CHOICES = [
        ('viewer', 'Viewer'),
        ('operator', 'Operator'),
        ('admin', 'Administrator'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='role')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='viewer')
    
    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"
    
    def can_view(self):
        return self.role in ['viewer', 'operator', 'admin']
    
    def can_configure(self):
        return self.role in ['operator', 'admin']
    
    def can_manage_users(self):
        return self.role == 'admin'


# Validation rules for pre-change checking
class ValidationRule(models.Model):
    RULE_TYPES = [
        ('blacklist', 'Blacklist Command'),
        ('warning', 'Warning Command'),
        ('syntax', 'Syntax Check'),
    ]
    
    id = models.AutoField(primary_key=True)
    rule_type = models.CharField(max_length=20, choices=RULE_TYPES)
    pattern = models.CharField(max_length=500)  # Command pattern to match
    description = models.TextField()  # Why this rule exists
    severity = models.CharField(max_length=20, default='high')  # high, medium, low
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.get_rule_type_display()}: {self.pattern}"


# Troubleshooting rules
class TroubleshootRule(models.Model):
    id = models.AutoField(primary_key=True)
    symptom = models.CharField(max_length=500)  # e.g., "Interface is down"
    category = models.CharField(max_length=100)  # interface, routing, acl, connectivity
    diagnostic_commands = models.TextField()  # Commands to run (JSON list)
    possible_causes = models.TextField()  # Common causes (JSON list)
    suggested_fixes = models.TextField()  # Fix commands (JSON list)
    priority = models.IntegerField(default=1)  # Order of checking
    
    def __str__(self):
        return f"{self.category}: {self.symptom}"
