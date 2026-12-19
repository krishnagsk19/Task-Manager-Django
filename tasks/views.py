from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.core.paginator import Paginator
from .models import Task
from .forms import TaskForm, RegisterForm


def is_manager(user):
    return user.is_superuser or user.groups.filter(name='Managers').exists()


def register(request):
    if request.user.is_authenticated:
        return redirect('task_list')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.username}! Your account has been created.')
            return redirect('task_list')
    else:
        form = RegisterForm()
    return render(request, 'registration/register.html', {'form': form})


@login_required
def task_list(request):
    manager_mode = is_manager(request.user)

    if manager_mode:
        user_tasks = Task.objects.select_related('user', 'category').all()
    else:
        user_tasks = Task.objects.select_related('category').filter(user=request.user)

    # 1. Dashboard counts
    total_count = user_tasks.count()
    todo_count = user_tasks.filter(status='todo').count()
    in_progress_count = user_tasks.filter(status='in_progress').count()
    done_count = user_tasks.filter(status='done').count()

    # 2. Search and Filter parameters
    search_query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '')
    priority_filter = request.GET.get('priority', '')

    filtered_tasks = user_tasks

    if search_query:
        filtered_tasks = filtered_tasks.filter(
            Q(title__icontains=search_query) | Q(description__icontains=search_query)
        )
    if status_filter:
        filtered_tasks = filtered_tasks.filter(status=status_filter)
    if priority_filter:
        filtered_tasks = filtered_tasks.filter(priority=priority_filter)

    # 3. Pagination (5 tasks per page)
    paginator = Paginator(filtered_tasks, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'tasks': page_obj,
        'page_obj': page_obj,
        'total_count': total_count,
        'todo_count': todo_count,
        'in_progress_count': in_progress_count,
        'done_count': done_count,
        'search_query': search_query,
        'status_filter': status_filter,
        'priority_filter': priority_filter,
        'is_manager': manager_mode,
    }
    return render(request, 'tasks/task_list.html', context)


@login_required
def task_detail(request, pk):
    if is_manager(request.user):
        task = get_object_or_404(Task, pk=pk)
    else:
        task = get_object_or_404(Task, pk=pk, user=request.user)
    return render(request, 'tasks/task_detail.html', {'task': task})


@login_required
def task_create(request):
    if request.method == 'POST':
        form = TaskForm(request.POST, request.FILES)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            messages.success(request, 'Task created successfully!')
            return redirect('task_list')
    else:
        form = TaskForm()
    return render(request, 'tasks/task_form.html', {'form': form, 'title': 'Create Task'})


@login_required
def task_update(request, pk):
    if is_manager(request.user):
        task = get_object_or_404(Task, pk=pk)
    else:
        task = get_object_or_404(Task, pk=pk, user=request.user)

    if request.method == 'POST':
        form = TaskForm(request.POST, request.FILES, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, 'Task updated successfully!')
            return redirect('task_list')
    else:
        form = TaskForm(instance=task)
    return render(request, 'tasks/task_form.html', {'form': form, 'title': 'Edit Task'})


@login_required
def task_delete(request, pk):
    if is_manager(request.user):
        task = get_object_or_404(Task, pk=pk)
    else:
        task = get_object_or_404(Task, pk=pk, user=request.user)

    if request.method == 'POST':
        task.delete()
        messages.success(request, 'Task deleted successfully!')
        return redirect('task_list')
    return render(request, 'tasks/task_confirm_delete.html', {'task': task})