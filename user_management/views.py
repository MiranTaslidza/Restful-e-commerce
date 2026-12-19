from django.contrib.auth.decorators import login_required, permission_required
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import get_user_model
from django.db.models import Exists, OuterRef, Q
from django.core.paginator import Paginator
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.views.decorators.http import require_POST

# forms
from .forms import BlockUserForm, UnblockUserForm

# services
from .services import block_user, unblock_user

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
    
    
    # Dohvaćanje odabranog statusa korisničkog računa.
    status_filter = request.GET.get('status', 'all')

    # Provjera dozvoljenih vrijednosti filtera.
    if status_filter not in ('all', 'active', 'blocked', 'deactivated', 'inactive'):
        status_filter = 'all'
    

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
).distinct().order_by('-date_joined', '-pk')
    
    # Pretraga kupaca prema unesenom pojmu.
    if search_query:
        customers_list = customers_list.filter(
            Q(username__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query)
        )
        
    # Filtriranje kupaca prema statusu korisničkog računa.
    if status_filter == 'active':
        customers_list = customers_list.filter(
            is_active=True,
            account_blocked=False,
            account_deactivated=False,
        )

    elif status_filter == 'blocked':
        customers_list = customers_list.filter(
            account_blocked=True,
        )

    elif status_filter == 'deactivated':
        customers_list = customers_list.filter(
            account_deactivated=True,
            account_blocked=False,
        )

    elif status_filter == 'inactive':
        customers_list = customers_list.filter(
            is_active=False,
            account_blocked=False,
            account_deactivated=False,
        )

    # Paginacija - učitavanje 25 kupaca po zahtjevu.
    paginator = Paginator(customers_list, 25)
    page_obj = paginator.get_page(request.GET.get('page', 1))

    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'status_filter': status_filter,
    }

    return render(
        request,
        'user_management/customers.html',
        context,
    )


# cusatomer detail
@login_required
@permission_required(
    'user_management.view_customers',
    raise_exception=True,
)
def customer_detail(request, pk):

    User = get_user_model()

    # Dohvaćanje odabranog kupca.
    customer = get_object_or_404(
        User.objects.select_related('profile').prefetch_related('addresses'),
        pk=pk,
        groups__name='Customer',
        is_superuser=False,
    )

    # Dohvaćanje aktivne blokade kupca.
    active_block = UserBlock.objects.select_related('blocked_by').filter(
        user=customer,
        unblocked_at__isnull=True,
    ).first()

    context = {
        'customer': customer,
        'account_blocked': active_block is not None,
        'active_block': active_block,
        'block_form': BlockUserForm(),
        'unblock_form': UnblockUserForm(),
    }

    return render(
        request,
        'user_management/customer_detail.html',
        context,
    )


# funkcija za blokiranje
@login_required
@permission_required('user_management.block_user', raise_exception=True)
@require_POST
def block_customer(request, pk):

    User = get_user_model()

    customer = get_object_or_404(
        User,
        pk=pk,
        groups__name='Customer',
        is_superuser=False,
    )

    form = BlockUserForm(request.POST)

    if form.is_valid():
        try:
            block_user(
                user=customer,
                blocked_by=request.user,
                reason=form.cleaned_data['reason'],
            )

            messages.success(request, 'Customer successfully blocked.')

        except ValidationError as error:
            messages.error(request, ' '.join(error.messages))

    else:
        messages.error(request, 'A blocking reason is required.')

    return redirect('user_management:customer_detail', pk=customer.pk)



# funkcija za deblokiranje
@login_required
@permission_required('user_management.unblock_user', raise_exception=True)
@require_POST
def unblock_customer(request, pk):

    User = get_user_model()

    customer = get_object_or_404(
        User,
        pk=pk,
        groups__name='Customer',
        is_superuser=False,
    )

    form = UnblockUserForm(request.POST)

    if form.is_valid():
        try:
            unblock_user(
                user=customer,
                unblocked_by=request.user,
                reason=form.cleaned_data['reason'],
            )

            messages.success(request, 'Customer successfully unblocked.')

        except ValidationError as error:
            messages.error(request, ' '.join(error.messages))

    else:
        messages.error(request, 'Invalid unblocking form.')

    return redirect('user_management:customer_detail', pk=customer.pk)

