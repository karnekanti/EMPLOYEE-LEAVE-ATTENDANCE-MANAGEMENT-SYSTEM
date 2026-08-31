import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from django.contrib import admin
from django.contrib.auth.models import AnonymousUser
from django.test import RequestFactory
from apps.departments.models import Department

User = get_user_model()

@pytest.mark.django_db
def test_user_login_success(client):
    user = User.objects.create_user(
        email="testuser@example.com",
        username="testuser",
        password="testpassword123"
    )
    url = reverse('token_obtain_pair')
    response = client.post(url, {
        "email": "testuser@example.com",
        "password": "testpassword123"
    }, content_type="application/json")

    assert response.status_code == status.HTTP_200_OK
    assert "access" in response.data
    assert "refresh" in response.data


@pytest.mark.django_db
def test_profile_cannot_change_role_or_department():
    original_department = Department.objects.create(name='Original')
    other_department = Department.objects.create(name='Other')
    user = User.objects.create_user(
        email='employee@example.com',
        username='employee',
        password='testpassword123',
        department=original_department,
    )
    client = APIClient()
    client.force_authenticate(user=user)

    response = client.patch(
        reverse('user_profile'),
        {'role': 'ADMIN', 'department': other_department.id, 'first_name': 'Updated'},
        content_type='application/json',
    )

    assert response.status_code == status.HTTP_200_OK
    user.refresh_from_db()
    assert user.role == User.Role.EMPLOYEE
    assert user.department == original_department
    assert user.first_name == 'Updated'


@pytest.mark.django_db
def test_admin_user_creation_form_requires_email():
    request = RequestFactory().get('/admin/accounts/customuser/add/')
    request.user = AnonymousUser()
    form_class = admin.site._registry[User].get_form(request, obj=None)

    assert 'email' in form_class.base_fields
    assert form_class.base_fields['email'].required is True
