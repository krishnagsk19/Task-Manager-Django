from rest_framework import permissions


def is_manager(user):
    return user.is_authenticated and user.groups.filter(name="Managers").exists()


class IsOwnerOrManager(permissions.BasePermission):
    """
    Object-level permission allowing task owners or users in the 'Managers' group
    to view or edit an object.
    """

    def has_object_permission(self, request, view, obj):
        return obj.user == request.user or is_manager(request.user)
