# Task Manager Web Application (Django + MySQL)

A full-stack task management web application built with **Python**, **Django**, **MySQL**, and **Bootstrap 5**. Includes user authentication, role-based Manager permissions, file attachments, real-time filtering/pagination, and an automated console email reminder command.

## Features

- **User Authentication & Ownership:** User registration, login/logout, and strict per-user task isolation.
- **Full CRUD & Categories:** Create, view, update, and delete tasks with priority levels (`Low`, `Medium`, `High`), statuses (`To Do`, `In Progress`, `Done`), due dates, and custom categories.
- **Status Summary Dashboard:** Live counters for Total, To Do, In Progress, and Done tasks.
- **Search, Filter & Pagination:** Search by title or description, filter by status and priority, and browse results 5 tasks per page.
- **File & Image Attachments:** Upload PDFs, images, or documents to tasks with direct view/download links.
- **Role-Based Manager Access (`Managers` Group):** Users assigned to the `Managers` group gain system-wide visibility across all users' tasks with `Manager View` and `Owner` badges.
- **Automated Console Email Reminders:** Custom management command (`python manage.py send_reminders`) that scans incomplete tasks due within 24 hours or overdue and dispatches formatted reminder emails to the console.

## Tech Stack

- **Backend:** Python, Django
- **Database:** MySQL
- **Frontend:** HTML5, Bootstrap 5, Django Templates

## Local Setup

1. **Clone the repository and enter the project directory:**
   ```bash
   git clone [https://github.com/Krishnagsk19/task-manager-django.git](https://github.com/Krishnagsk19/task-manager-django.git)
   cd task-manager-django