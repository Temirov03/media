import os
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import UploadedFile
from .forms import UploadForm
from django.shortcuts import get_object_or_404
from django.contrib import messages

@login_required
def dashboard(request):
    files = UploadedFile.objects.filter(user=request.user)
    for f in files:
        ext = os.path.splitext(f.file.name)[1].lower()
        if ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp']:
            f.type = 'image'
        elif ext in ['.mp4', '.webm', '.ogg']:
            f.type = 'video'
        elif ext in ['.mkv', '.avi', '.mov', '.flv', '.3gp']:
            f.type = 'unsupported_video'
        else:
            f.type = 'other'

    if request.method == 'POST':
        form = UploadForm(request.POST, request.FILES)
        if form.is_valid():
            file = form.save(commit=False)
            file.user = request.user
            file.save()
            return redirect('dashboard')
    else:
        form = UploadForm()
    return render(request, 'files/dashboard.html', {'form': form, 'files': files})


@login_required
def delete_file(request, file_id):
    file = get_object_or_404(UploadedFile, id=file_id, user=request.user)
    file_path = file.file.path
    file.delete()
    if os.path.exists(file_path):
        os.remove(file_path)
    messages.success(request, "🗑️ Fayl o‘chirildi.")
    return redirect('dashboard')