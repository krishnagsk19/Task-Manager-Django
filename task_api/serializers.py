from django.utils import timezone
from django.contrib.auth.models import User
from rest_framework import serializers
from tasks.models import Task, Category

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email", "date_joined")
        read_only_fields = ("id", "username", "date_joined")



class RegisterSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(
        write_only=True,
        min_length=8,
        error_messages={
            "min_length": "Password must be at least 8 characters long.",
            "blank": "Password cannot be blank.",
        },
    )

    class Meta:
        model = User
        fields = ("id", "username", "email", "password")

    def validate_username(self, value):
        cleaned = value.strip()
        if len(cleaned) < 3:
            raise serializers.ValidationError("Username must be at least 3 characters long.")
        if User.objects.filter(username__iexact=cleaned).exists():
            raise serializers.ValidationError("A user with this username already exists.")
        return cleaned

    def validate_email(self, value):
        cleaned = value.strip().lower()
        if User.objects.filter(email__iexact=cleaned).exists():
            raise serializers.ValidationError("This email address is already registered.")
        return cleaned

    def create(self, validated_data):
        return User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password"],
        )


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "created_at")
        read_only_fields = ("id", "created_at")

    def validate_name(self, value):
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise serializers.ValidationError("Category name must be at least 2 characters.")

        user = self.context["request"].user
        qs = Category.objects.filter(user=user, name__iexact=cleaned)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("You already have a category with this name.")
        return cleaned


class TaskSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source="user.username")
    category_name = serializers.ReadOnlyField(source="category.name")

    class Meta:
        model = Task
        fields = (
            "id",
            "user",
            "category",
            "category_name",
            "title",
            "description",
            "due_date",
            "priority",
            "status",
            "attachment",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "user", "created_at", "updated_at")
        extra_kwargs = {
            "title": {
                "error_messages": {
                    "blank": "Task title cannot be empty.",
                    "required": "Task title is required.",
                }
            }
        }

    def validate_title(self, value):
        cleaned = value.strip()
        if len(cleaned) < 3:
            raise serializers.ValidationError("Task title must be at least 3 characters long.")
        return cleaned

    def validate_due_date(self, value):
        # Allow keeping an existing due_date on PATCH/PUT, but block new past due dates
        if value and value < timezone.localdate():
            if not self.instance or self.instance.due_date != value:
                raise serializers.ValidationError("Due date cannot be in the past.")
        return value

    def validate_category(self, value):
        # Prevent linking another user's category ID to your task
        request = self.context.get("request")
        if value and request and value.user != request.user:
            raise serializers.ValidationError("Invalid category: it does not belong to your account.")
        return value

    def validate_attachment(self, value):
        if value:
            max_size_mb = 5
            if value.size > max_size_mb * 1024 * 1024:
                raise serializers.ValidationError(f"Attachment size cannot exceed {max_size_mb} MB.")
        return value

    def validate(self, attrs):
        # Object-level rule: high-priority tasks that aren't completed must have a due_date
        priority = attrs.get("priority", getattr(self.instance, "priority", None))
        status = attrs.get("status", getattr(self.instance, "status", "todo"))
        due_date = attrs.get("due_date", getattr(self.instance, "due_date", None))

        if priority == "high" and status != "done" and not due_date:
            raise serializers.ValidationError(
                {"due_date": "High-priority tasks must include a due_date."}
            )
        return attrs
