"""

File: devices/views/troubleshoot_view.py

Purpose:
    Views for network troubleshooting with guided diagnostics

"""
from django.views import View
from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from devices.models import Device
from devices.services import NetworkTroubleshooter


@method_decorator(login_required, name='dispatch')
class TroubleshootView(View):
    """Main troubleshooting interface"""
    template = 'troubleshoot.html'
    
    def get(self, request, device_id):
        device = Device.objects.get(id=device_id)
        troubleshooter = NetworkTroubleshooter()
        
        # Get all categories
        categories = troubleshooter.get_all_categories()
        
        # Get selected category if any
        selected_category = request.GET.get('category')
        rules = []
        if selected_category:
            rules = troubleshooter.get_rules_by_category(selected_category)
        
        args = {
            'device': device,
            'categories': categories,
            'selected_category': selected_category,
            'rules': rules
        }
        return render(request, self.template, args)


@method_decorator(login_required, name='dispatch')
class GuidedSolutionView(View):
    """Show guided solution for a specific issue"""
    template = 'guided_solution.html'
    
    def get(self, request, device_id):
        device = Device.objects.get(id=device_id)
        category = request.GET.get('category')
        symptom = request.GET.get('symptom')
        
        troubleshooter = NetworkTroubleshooter()
        solution = troubleshooter.get_guided_solution(category, symptom)
        
        args = {
            'device': device,
            'solution': solution
        }
        return render(request, self.template, args)


@method_decorator(login_required, name='dispatch')
class RunDiagnosticsView(View):
    """Run diagnostic commands for a rule"""
    template = 'diagnostics_result.html'
    
    def post(self, request, device_id):
        device = Device.objects.get(id=device_id)
        rule_index = int(request.POST.get('rule_index', 0))
        
        troubleshooter = NetworkTroubleshooter()
        results = troubleshooter.run_diagnostics(device, rule_index)
        
        args = {
            'device': device,
            'results': results
        }
        return render(request, self.template, args)
