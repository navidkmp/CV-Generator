import io
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.template.loader import get_template
from xhtml2pdf import pisa
from myapp.models import Profile

FIELDS = ['name', 'email', 'phone', 'degree', 'school',
          'university', 'summary', 'previous_work', 'skills']


def get_key(request):
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key


def get_mine(request, id):
    return get_object_or_404(Profile, id=id, session_key=get_key(request))


def dashboard(request):
    resumes = Profile.objects.filter(session_key=get_key(request))
    return render(request, 'myapp/dashboard.html', {'resumes': resumes})


def save_profile(request):
    if request.method == 'POST':
        data = {f: request.POST.get(f) for f in FIELDS}
        Profile.objects.create(session_key=get_key(request), **data)
        return redirect('myapp:dashboard')
    return render(request, 'myapp/accept.html')


def resume(request, id):
    return render(request, 'myapp/resume.html', {'user_profile': get_mine(request, id)})


def download_resume(request, id):
    user_profile = get_mine(request, id)
    html = get_template('myapp/download_resume.html').render({'user_profile': user_profile})

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="CV_{user_profile.id}.pdf"'
    status = pisa.CreatePDF(io.BytesIO(html.encode('utf-8')), dest=response, encoding='utf-8')
    if status.err:
        return HttpResponse('Error generating PDF', status=500)
    return response


def edit_resume(request, id):
    profile = get_mine(request, id)
    if request.method == 'POST':
        for f in FIELDS:
            setattr(profile, f, request.POST.get(f))
        profile.save()
        return redirect('myapp:dashboard')
    return render(request, 'myapp/accept.html', {'user_profile': profile})


def delete_resume(request, id):
    profile = get_mine(request, id)
    if request.method == 'POST':
        profile.delete()
    return redirect('myapp:dashboard')