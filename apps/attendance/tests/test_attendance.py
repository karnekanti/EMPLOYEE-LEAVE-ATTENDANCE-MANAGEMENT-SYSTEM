import pytest
from rest_framework import status
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model

User = get_user_model()

@pytest.mark.django_db
def test_clock_in_and_duplicate_prevention():
    user = User.objects.create_user(
        email="emp@example.com",
        username="emp",
        password="password123"
    )
    client = APIClient()
    client.force_authenticate(user=user)

    url = '/api/v1/attendance/clock-in/'
    
    # First clock-in must succeed
    response = client.post(url)
    assert response.status_code == status.HTTP_201_CREATED

    # Duplicate clock-in on the same day must fail
    response_duplicate = client.post(url)
    assert response_duplicate.status_code == status.HTTP_400_BAD_REQUEST