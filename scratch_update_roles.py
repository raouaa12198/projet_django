from django.contrib.auth.models import User
from accounts.models import Profile

u1 = User.objects.filter(username='rawaa').first()
if u1:
    p1, _ = Profile.objects.get_or_create(user=u1)
    p1.role = 'donor'
    p1.save()
    print("User 'rawaa' updated to role 'donor'")
else:
    print("User 'rawaa' not found")

u2 = User.objects.filter(username='hopital el rabta').first()
if u2:
    p2, _ = Profile.objects.get_or_create(user=u2)
    p2.role = 'admin'
    p2.save()
    u2.is_staff = True
    u2.is_superuser = True
    u2.save()
    print("User 'hopital el rabta' updated to role 'admin' and superuser")
else:
    print("User 'hopital el rabta' not found")
