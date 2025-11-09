# NetManager Enhancement Implementation Guide

## Overview
This guide covers the simplified implementation of core NCM features for your project:
- Multi-version backup system
- Configuration diff viewer
- Pre-change validation
- One-click rollback
- Rule-based troubleshooter
- Basic RBAC (3 roles)

## What Has Been Added

### 1. Enhanced Database Models (`devices/models.py`)
- **Backup Model**: Extended with `version`, `created_at`, `description` fields
- **UserRole Model**: Simple RBAC with viewer/operator/admin roles
- **ValidationRule Model**: Store validation rules (blacklist/warning patterns)
- **TroubleshootRule Model**: Store troubleshooting scenarios

### 2. New Services (`devices/services/`)
- **validator.py**: Pre-change validation with command blacklist/warnings
- **diff_service.py**: Configuration comparison and diff generation
- **troubleshooter.py**: Rule-based diagnostic guidance
- **rollback_service.py**: One-click configuration restoration

### 3. New Views (`devices/views/`)
- **backup_view.py**: Backup list, diff viewer, rollback interface
- **troubleshoot_view.py**: Troubleshooting wizard
- **validation_view.py**: Configuration validation before deployment

### 4. Updated Controllers
- **cisco_controller.py**: Updated backup function to support versioning

## Installation Steps

### Step 1: Create Database Migrations

```bash
cd "c:\private\External Project\Kaushalya\NetManager-main\NetManager"
python manage.py makemigrations devices
```

### Step 2: Apply Migrations

```bash
python manage.py migrate
```

### Step 3: Create Initial Data (Optional)

Run Python shell to add default validation rules:

```bash
python manage.py shell
```

Then in the shell:

```python
from devices.models import ValidationRule, TroubleshootRule

# Add default validation rules
ValidationRule.objects.create(
    rule_type='blacklist',
    pattern=r'^no\s+ip\s+route\s+0\.0\.0\.0',
    description='Removing default route is dangerous',
    severity='high'
)

ValidationRule.objects.create(
    rule_type='warning',
    pattern=r'^shutdown',
    description='Interface will be disabled',
    severity='medium'
)

# Troubleshooting rules are built-in, but you can add custom ones
print("Default rules created!")
exit()
```

### Step 4: Assign User Roles

```bash
python manage.py shell
```

```python
from django.contrib.auth.models import User
from devices.models import UserRole

# Assign admin role to your user
user = User.objects.get(username='your_username')
UserRole.objects.create(user=user, role='admin')

exit()
```

### Step 5: Run the Server

```bash
python manage.py runserver
```

## New Features Usage

### 1. Multi-Version Backups
- Navigate to device details
- Click "Backups" to see all versions
- Each backup is numbered (v1, v2, v3...)
- System keeps last 10 backups automatically

### 2. Configuration Diff
- Go to Backups page
- Select two backup versions
- Click "Compare" to see differences
- Color-coded: Green = added, Red = removed

### 3. Pre-Change Validation
- When configuring device
- Commands are automatically validated
- **Blocked**: Dangerous commands won't execute
- **Warning**: Requires confirmation before applying

### 4. One-Click Rollback
- Go to Backups page
- Click "Rollback" on any backup version
- Preview changes before confirming
- Automatic backup created before rollback

### 5. Troubleshooter
- Navigate to device
- Click "Troubleshoot"
- Select issue category:
  - Interface problems
  - Connectivity issues
  - Routing problems
  - ACL issues
  - DHCP problems
- Follow guided steps

### 6. Role-Based Access
- **Viewer**: Read-only access
- **Operator**: Can configure and backup
- **Admin**: Full access + user management

## File Structure

```
NetManager/
├── devices/
│   ├── models.py              # Enhanced with new models
│   ├── admin.py               # Registered new models
│   ├── urls.py                # Added new URL patterns
│   ├── controllers/
│   │   └── cisco_controller.py  # Updated backup function
│   ├── factory/
│   │   └── backup_factory.py    # Enhanced for versioning
│   ├── services/              # NEW: Core business logic
│   │   ├── __init__.py
│   │   ├── validator.py
│   │   ├── diff_service.py
│   │   ├── troubleshooter.py
│   │   └── rollback_service.py
│   └── views/
│       ├── backup_view.py     # NEW
│       ├── troubleshoot_view.py  # NEW
│       └── validation_view.py    # NEW
```

## Next Steps: Create Templates

You need to create HTML templates for the new views:

### Required Templates (in `NetManager/templates/`)

1. **backup_list.html** - List all backups with versions
2. **backup_diff.html** - Show configuration differences
3. **rollback.html** - Rollback confirmation page
4. **troubleshoot.html** - Troubleshooting main page
5. **guided_solution.html** - Step-by-step solution guide
6. **diagnostics_result.html** - Diagnostic command results
7. **validation_confirm.html** - Validation warning confirmation

## Testing Checklist

- [ ] Create a device
- [ ] Create multiple backups (v1, v2, v3)
- [ ] Compare two backup versions
- [ ] Attempt dangerous command (should be blocked)
- [ ] Attempt warning command (should ask confirmation)
- [ ] Perform rollback to previous version
- [ ] Use troubleshooter for interface issue
- [ ] Assign different roles to users
- [ ] Test role permissions

## Key Features Summary

| Feature | Status | Complexity |
|---------|--------|------------|
| Multi-version backups | ✅ Implemented | Simple |
| Configuration diff | ✅ Implemented | Simple |
| Pre-change validation | ✅ Implemented | Simple |
| One-click rollback | ✅ Implemented | Medium |
| Rule-based troubleshooter | ✅ Implemented | Medium |
| Basic RBAC | ✅ Implemented | Simple |
| Audit trail enhancement | ⚠️ Partial (existing) | - |

## Validation Rules Examples

### Blacklist Patterns (Blocked)
- `^no\s+ip\s+route\s+0\.0\.0\.0` - Removing default route
- `^erase\s+` - Erase commands
- `^reload` - Reload without save
- `^format\s+` - Format commands

### Warning Patterns (Confirmation Required)
- `^shutdown` - Disabling interface
- `^no\s+ip\s+access-group` - Removing ACL
- `^no\s+access-list` - Deleting ACL

## Troubleshooting Scenarios Included

1. **Interface is down** - Check shutdown status, cables, speed/duplex
2. **Cannot ping remote host** - Check routes, ACLs, interfaces
3. **Routing not working** - Verify routing table, protocols
4. **ACL blocking traffic** - Check ACL order, implicit deny
5. **DHCP not working** - Check pool, service status, helper-address

## Time Estimate

- **Backend (Done)**: 2 weeks ✅
- **Templates**: 1-2 weeks
- **Testing & Polish**: 1 week
- **Total**: 4-5 weeks

## Notes

- All services use simple, straightforward logic
- No complex AI or machine learning
- Built on existing NetManager foundation
- Easy to extend with more rules
- Suitable for academic project demonstration

## Support

For questions or issues:
1. Check model definitions in `devices/models.py`
2. Review service logic in `devices/services/`
3. Test with Django shell for debugging
4. Check Django logs for errors
