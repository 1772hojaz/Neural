from django.shortcuts import render
from django.contrib.auth.decorators import login_required


@login_required
def index(request):
    """Placeholder CHW dashboard/index view"""
    return render(request, 'chw/index.html', {})
