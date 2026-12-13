from django.contrib.auth.decorators import login_required, permission_required
from django.shortcuts import render
from django.contrib.auth import get_user_model
from django.db.models import Exists, OuterRef, Q



# models
from users.models.profile_model import Profile
from .models import UserBlock


@login_required
@permission_required(
    'user_management.view_dashboard',
    raise_exception=True,
)
def dashboard(request):

    User = get_user_model()

    # Grupe zaposlenika.
    employee_groups = [
        'Seller',
        'Warehouse Manager',
        'Accountant',
        'Support',
        'Director',
        'Administrator',
    ]

    # Korisnici s aktivnom blokadom.
    blocked_user_ids = UserBlock.objects.filter(
        unblocked_at__isnull=True,
    ).values_list('user_id', flat=True)

    # Deaktivirani korisnici.
    deactivated_user_ids = Profile.objects.filter(
        deactivated_at__isnull=False,
    ).values_list('user_id', flat=True)

    # Ukupan broj kupaca.
    total_customers = User.objects.filter(
        groups__name='Customer',
        is_superuser=False,
    ).distinct().count()

    # Ukupan broj zaposlenika.
    total_employees = User.objects.filter(
        groups__name__in=employee_groups,
        is_superuser=False,
    ).distinct().count()

    # Ukupan broj aktivnih korisnika.
    active_users = User.objects.filter(
        is_active=True,
        is_superuser=False,
    ).exclude(
        pk__in=blocked_user_ids,
    ).exclude(
        pk__in=deactivated_user_ids,
    ).count()

    # Ukupan broj blokiranih korisnika.
    blocked_users = blocked_user_ids.distinct().count()
    
    # Korisnici koje administrator ima pravo pregledati.
    allowed_users = Q(pk__in=[])

    if request.user.has_perm('user_management.view_customers'):
        allowed_users |= Q(groups__name='Customer')

    if request.user.has_perm('user_management.view_employees'):
        allowed_users |= Q(groups__name__in=employee_groups)

    # Posljednjih pet registriranih korisnika.
    recent_users = User.objects.filter(
        allowed_users,
        is_superuser=False,
    ).annotate(
        account_blocked=Exists(
            UserBlock.objects.filter(
                user_id=OuterRef('pk'),
                unblocked_at__isnull=True,
            )
        ),
        account_deactivated=Exists(
            Profile.objects.filter(
                user_id=OuterRef('pk'),
                deactivated_at__isnull=False,
            )
        ),
    ).prefetch_related(
        'groups',
    ).distinct().order_by('-date_joined', '-pk')[:5]

    context = {
        'total_customers': total_customers,
        'total_employees': total_employees,
        'active_users': active_users,
        'blocked_users': blocked_users,
        'recent_users': recent_users,
    }

    return render(
        request,
        'user_management/dashboard.html',
        context,
    )
    


# users
@login_required
@permission_required(
    'user_management.view_customers',
    raise_exception=True,
)
def customers(request):

    User = get_user_model()
    
    # Dohvaćanje pojma za pretragu iz URL-a.
    search_query = request.GET.get('q', '').strip()

    customers_list = User.objects.filter(
        groups__name='Customer',
        is_superuser=False,
    ).annotate(
    account_blocked=Exists(
        UserBlock.objects.filter(
            user_id=OuterRef('pk'),
            unblocked_at__isnull=True,
        )
    ),
    account_deactivated=Exists(
        Profile.objects.filter(
            user_id=OuterRef('pk'),
            deactivated_at__isnull=False,
        )
    ),
).distinct().order_by('-date_joined')
    
    # Pretraga kupaca prema unesenom pojmu.
    if search_query:
        customers_list = customers_list.filter(
            Q(username__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query)
        )

    context = {
        'customers_list': customers_list,
        'search_query': search_query,
    }

    return render(
        request,
        'user_management/customers.html',
        context,
    )