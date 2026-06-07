from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Count, Q, Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from authentication.models import User, Staff
from payment.models import Payments
from chat.notifications import notify_staff, notify_user
from mainpage.models import Contact, DomesticLoadQuote, IndustrialCoolingQuote, IndustrialLoadQuote

from .forms import StaffPaymentUpdateForm, StaffCreateForm, StaffUpdateForm, UserUpdateForm
from django.contrib.auth.models import Group


def admin_required(view_func):
    """Decorator that allows only superusers or staff in Admin group. Returns 403 if not authorized."""
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return HttpResponse("Authentication required", status=401)
        if request.user.is_superuser:
            return view_func(request, *args, **kwargs)
        try:
            staff = Staff.objects.get(email=request.user.email)
            if staff.groups.filter(name='Admin').exists():
                return view_func(request, *args, **kwargs)
        except Staff.DoesNotExist:
            pass
        return HttpResponse("You don't have permission to access this page.", status=403)
    return _wrapped_view


def staff_required(view_func):
    """Allow any authenticated staff member (or regular user) to access the view without redirecting to home."""
    # Use login_required with the project's login URL.
    return login_required(login_url='authentication:userlogin')(view_func)


@staff_required
def staff_index(request):
    payments = Payments.objects.select_related('user').order_by('-created_at')
    users = User.objects.all().order_by('-id')
    recent_contacts = Contact.objects.all().order_by('-created_at')[:10]

    payment_stats = payments.aggregate(
        total_transactions=Count('id'),
        successful_transactions=Count('id', filter=Q(status__in=['success', 'successful'])),
        pending_logistics=Count('id', filter=~Q(logistics_status='delivered')),
        total_revenue=Sum('total_amount', filter=Q(status__in=['success', 'successful'])),
    )

    context = {
        'users': users[:10],
        'total_user_count': users.count(),
        'recent_payments': payments[:10],
        'payment_stats': payment_stats,
        'recent_contacts': recent_contacts,
        'total_contact_count': Contact.objects.count(),
        'domestic_quote_count': DomesticLoadQuote.objects.count(),
        'cooling_quote_count': IndustrialCoolingQuote.objects.count(),
        'industrial_quote_count': IndustrialLoadQuote.objects.count(),
        'total_quote_count': DomesticLoadQuote.objects.count() + IndustrialCoolingQuote.objects.count() + IndustrialLoadQuote.objects.count(),
    }
    return render(request, "staffpages/index.html", context)


@staff_required
def contact_messages(request):
    """Dedicated page listing all contact-us messages for staff with search, date filter, and subject categorization."""
    query = request.GET.get('q', '')
    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')
    selected_subject = request.GET.get('subject', '')

    contacts = Contact.objects.all().order_by('-created_at')

    if query:
        contacts = contacts.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(email__icontains=query) |
            Q(subject__icontains=query) |
            Q(subject_description__icontains=query)
        )

    if start_date:
        contacts = contacts.filter(created_at__date__gte=start_date)

    if end_date:
        contacts = contacts.filter(created_at__date__lte=end_date)

    if selected_subject:
        contacts = contacts.filter(subject=selected_subject)

    # Fetch unique subjects dynamically for the dropdown categorization filter
    all_subjects = Contact.objects.values_list('subject', flat=True).distinct().order_by('subject')
    all_subjects = [s for s in all_subjects if s]

    context = {
        'contacts': contacts,
        'query': query,
        'start_date': start_date,
        'end_date': end_date,
        'selected_subject': selected_subject,
        'all_subjects': all_subjects,
    }
    return render(request, 'staffpages/pages/contact_messages.html', context)


@staff_required
def user_payment(request):
    payments = Payments.objects.select_related('user').order_by('-created_at')
    status = request.GET.get('status')
    logistics_status = request.GET.get('logistics_status')
    query = request.GET.get('q')

    if status:
        payments = payments.filter(status=status)

    if logistics_status:
        payments = payments.filter(logistics_status=logistics_status)

    if query:
        payments = payments.filter(
            Q(email__icontains=query)
            | Q(first_name__icontains=query)
            | Q(refs_pay__icontains=query)
            | Q(reference__icontains=query)
            | Q(tracking_number__icontains=query)
        )

    context = {
        'payment': payments,
        'payment_status_choices': Payments.PAYMENT_STATUS_CHOICES,
        'logistics_status_choices': Payments.LOGISTICS_STATUS_CHOICES,
        'selected_status': status or '',
        'selected_logistics_status': logistics_status or '',
        'query': query or '',
    }
    return render(request, "staffpages/pages/all_payment.html", context)


@staff_required
def payment_detail(request, payment_id):
    payment = get_object_or_404(Payments.objects.select_related('user'), id=payment_id)

    if request.method == 'POST':
        previous_logistics_status = payment.logistics_status
        previous_payment_status = payment.status
        previous_tracking_number = payment.tracking_number
        form = StaffPaymentUpdateForm(request.POST, instance=payment)
        if form.is_valid():
            updated_payment = form.save(commit=False)
            now = timezone.now()

            if updated_payment.logistics_status in ['dispatched', 'in_transit'] and not updated_payment.dispatched_at:
                updated_payment.dispatched_at = now

            if updated_payment.logistics_status == 'delivered' and not updated_payment.delivered_at:
                updated_payment.delivered_at = now
                if not updated_payment.dispatched_at:
                    updated_payment.dispatched_at = now

            updated_payment.save()
            messages.success(request, "Transaction and logistics details updated.")

            if previous_logistics_status != updated_payment.logistics_status:
                messages.info(request, f"Logistics moved to {updated_payment.get_logistics_status_display()}.")
                notify_user(
                    updated_payment.user_id,
                    "Order tracking updated",
                    f"Your order is now {updated_payment.get_logistics_status_display()}.",
                    "",
                    "info",
                )

                notify_staff(
                    "Logistics updated",
                    f"Transaction #{updated_payment.id} is now {updated_payment.get_logistics_status_display()}.",
                    reverse('staffpage:payment_detail', args=[updated_payment.id]),
                    "info",
                )

            if previous_tracking_number != updated_payment.tracking_number and updated_payment.tracking_number:
                notify_user(
                    updated_payment.user_id,
                    "Tracking number assigned",
                    f"{updated_payment.courier_name or 'Courier'} tracking number: {updated_payment.tracking_number}",
                    updated_payment.tracking_url or "",
                    "success",
                )

            if previous_payment_status != updated_payment.status:
                notify_user(
                    updated_payment.user_id,
                    "Payment status updated",
                    f"Your payment status is now {updated_payment.get_status_display()}.",
                    "",
                    "info",
                )

            return redirect('staffpage:payment_detail', payment_id=payment.id)
    else:
        form = StaffPaymentUpdateForm(instance=payment)

    context = {
        'payment': payment,
        'form': form,
        'basket_items': payment.get_basket_items(),
    }
    return render(request, "staffpages/pages/payment_detail.html", context)


@admin_required
def register_staff(request):
    if request.method == 'POST':
        form = StaffCreateForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Staff user registered successfully.')
            return redirect('staffpage:manage_staff')
    else:
        form = StaffCreateForm()

    return render(request, 'staffpages/pages/register_staff.html', {'form': form})

@staff_required
def manage_staff(request):
    """Display list of staff members. Admins see edit/delete actions."""
    # Determine if the current user is an admin
    is_admin = request.user.is_superuser
    if not is_admin:
        try:
            staff_obj = Staff.objects.get(email=request.user.email)
            is_admin = staff_obj.groups.filter(name='Admin').exists()
        except Staff.DoesNotExist:
            pass
    staff_qs = Staff.objects.all().order_by('-id')
    context = {
        'admin_staff': staff_qs,
        'total_staff': staff_qs.count(),
        'is_admin': is_admin,
    }
    return render(request, 'staffpages/pages/staff_manage.html', context)


@staff_required
def users_list(request):
    query = request.GET.get('q', '')

    # Determine if the current user is an admin
    current_user_is_admin = request.user.is_superuser
    if not current_user_is_admin:
        try:
            staff = Staff.objects.get(email=request.user.email)
            current_user_is_admin = staff.groups.filter(name='Admin').exists()
        except Staff.DoesNotExist:
            pass

    # Non-admin staff see only non-staff (customer) users
    users = User.objects.filter(is_staff=False).order_by('-id')

    if query:
        users = users.filter(
            Q(email__icontains=query)
            | Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
            | Q(username__icontains=query)
        )

    context = {
        'users': users,
        'query': query,
        'is_admin': current_user_is_admin,
    }
    return render(request, 'staffpages/pages/users_list.html', context)


@admin_required
def edit_staff(request, user_id):
    staff = get_object_or_404(Staff, id=user_id)
    if request.method == 'POST':
        form = StaffUpdateForm(request.POST, instance=staff)
        if form.is_valid():
            form.save()
            messages.success(request, 'Staff updated.')
            return redirect('staffpage:manage_staff')
    else:
        form = StaffUpdateForm(instance=staff)
    return render(request, 'staffpages/pages/staff_edit.html', {'form': form, 'user_obj': staff})


@admin_required
def delete_staff(request, user_id):
    staff = get_object_or_404(Staff, id=user_id)
    if request.method == 'POST':
        staff.delete()
        messages.success(request, 'Staff deleted.')
        return redirect('staffpage:manage_staff')
    return render(request, 'staffpages/pages/confirm_delete.html', {'object': staff, 'type': 'staff'})




@staff_required
def edit_user(request, user_id):
    # Verify admin privileges before allowing edit
    # Verify admin privileges before allowing edit
    is_admin = request.user.is_superuser
    if not is_admin:
        try:
            staff = Staff.objects.get(email=request.user.email)
            is_admin = staff.groups.filter(name='Admin').exists()
        except Staff.DoesNotExist:
            is_admin = False
    if not is_admin:
        return HttpResponse("You don't have permission to edit users.", status=403)

    user = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        form = UserUpdateForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, 'User updated.')
            return redirect('staffpage:users_list')
    else:
        form = UserUpdateForm(instance=user)
    return render(request, 'staffpages/pages/user_edit.html', {'form': form, 'user_obj': user})


@staff_required
def delete_user(request, user_id):
    # Verify admin privileges before allowing delete
    # Verify admin privileges before allowing delete
    is_admin = request.user.is_superuser
    if not is_admin:
        try:
            staff = Staff.objects.get(email=request.user.email)
            is_admin = staff.groups.filter(name='Admin').exists()
        except Staff.DoesNotExist:
            is_admin = False
    if not is_admin:
        # Permission denied – return simple HttpResponse
        return HttpResponse("You don't have permission to delete users.", status=403)

    user = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        user.delete()
        messages.success(request, 'User deleted.')
        return redirect('staffpage:users_list')
    return render(request, 'staffpages/pages/confirm_delete.html', {'object': user, 'type': 'user'})


@staff_required
def quote_requests(request):
    """Display all quote requests (Domestic Load, Industrial Cooling, Industrial Load) for staff."""
    tab = request.GET.get('tab', 'domestic')
    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')
    search_query = request.GET.get('q', '')

    context = {
        'active_tab': tab,
        'start_date': start_date,
        'end_date': end_date,
        'search_query': search_query,
    }

    # Get base queryset
    if tab == 'domestic':
        queryset = DomesticLoadQuote.objects.all()
    elif tab == 'cooling':
        queryset = IndustrialCoolingQuote.objects.all()
    elif tab == 'industrial':
        queryset = IndustrialLoadQuote.objects.all()
    else:
        queryset = DomesticLoadQuote.objects.all()
        context['active_tab'] = 'domestic'

    # Apply date filters
    if start_date:
        queryset = queryset.filter(requested_at__date__gte=start_date)
    if end_date:
        queryset = queryset.filter(requested_at__date__lte=end_date)

    # Apply search filter
    if search_query:
        queryset = queryset.filter(
            Q(fullname__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(mobile__icontains=search_query)
        )

    context['quotes'] = queryset.order_by('-requested_at')
    return render(request, 'staffpages/pages/quote_requests.html', context)
