"""

File: devices/views/validation_view.py

Purpose:
    Views for configuration validation before deployment

"""
from django.views import View
from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.http import JsonResponse
from devices.models import Device
from devices.services import validate_configuration
from devices.controllers import cisco_controller


@method_decorator(login_required, name='dispatch')
class ValidateConfigView(View):
    """Validate configuration before applying"""
    
    def post(self, request, device_id):
        device = Device.objects.get(id=device_id)
        config_commands = request.POST.get('commands', '')
        
        # Validate the commands
        validation_result = validate_configuration(config_commands)
        
        # Return JSON response for AJAX calls
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse(validation_result)
        
        # For regular POST, store in session and redirect
        request.session['validation_result'] = validation_result
        request.session['pending_commands'] = config_commands
        
        if validation_result['status'] == 'blocked':
            messages.error(request, f"Configuration blocked: {validation_result['blocked_count']} dangerous commands detected")
            return redirect('devices:Device-Config', device_id=device_id)
        elif validation_result['status'] == 'warning':
            messages.warning(request, f"Configuration has {validation_result['warning_count']} warnings. Review before applying.")
            return render(request, 'validation_confirm.html', {
                'device': device,
                'validation_result': validation_result,
                'commands': config_commands
            })
        else:
            # No issues, apply directly
            return self._apply_config(request, device, config_commands)
    
    def _apply_config(self, request, device, commands):
        """Apply validated configuration"""
        cmd_list = commands.split('\n')
        result = cisco_controller.configure(device, cmd_list)
        
        if result is True:
            messages.success(request, 'Configuration applied successfully')
        else:
            messages.error(request, f'Configuration failed: {str(result)}')
        
        return redirect('devices:Device-Config', device_id=device.id)


@method_decorator(login_required, name='dispatch')
class ApplyWithWarningsView(View):
    """Apply configuration despite warnings"""
    
    def post(self, request, device_id):
        device = Device.objects.get(id=device_id)
        commands = request.POST.get('commands', '')
        
        # User confirmed, apply the configuration
        cmd_list = commands.split('\n')
        result = cisco_controller.configure(device, cmd_list)
        
        if result is True:
            messages.success(request, 'Configuration applied successfully (warnings acknowledged)')
        else:
            messages.error(request, f'Configuration failed: {str(result)}')
        
        return redirect('devices:Device-Config', device_id=device.id)
