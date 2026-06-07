from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.decorators.csrf import ensure_csrf_cookie
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

from authentication.models import User

from .models import ChatMessage, Conversation
from .services import create_chat_message, serialize_chat_message, user_can_access_conversation


def staff_required(view_func):
    return login_required(login_url='authentication:userlogin')(
        user_passes_test(lambda user: user.is_staff, login_url='mainpage:home')(view_func)
    )


@login_required(login_url='authentication:userlogin')
@ensure_csrf_cookie
def customer_chat(request):
    if request.user.is_staff:
        return redirect('chat:staff_inbox')

    conversation = Conversation.objects.filter(
        customer=request.user,
        is_closed=False,
    ).first()

    if not conversation:
        conversation = Conversation.objects.create(
            customer=request.user,
            subject='Customer support',
        )

    ChatMessage.objects.filter(
        conversation=conversation,
        sender__is_staff=True,
        is_read_by_customer=False,
    ).update(is_read_by_customer=True)

    return render(
        request,
        'chat/customer_chat.html',
        {
            'conversation': conversation,
            'messages': conversation.messages.select_related('sender'),
        },
    )


@staff_required
def staff_inbox(request):
    if request.method == 'POST':
        customer_id = request.POST.get('customer_id')
        subject = request.POST.get('subject') or 'Customer support'
        customer = get_object_or_404(User, id=customer_id, is_staff=False)
        conversation = Conversation.objects.filter(customer=customer, is_closed=False).first()

        if not conversation:
            conversation = Conversation.objects.create(
                customer=customer,
                assigned_staff=request.user,
                subject=subject,
            )
            messages.success(request, f"Conversation started with {customer.email}.")
        else:
            messages.info(request, f"Open conversation found for {customer.email}.")

        return redirect('chat:conversation_detail', conversation_id=conversation.id)

    query = request.GET.get('q', '')
    conversations = Conversation.objects.select_related(
        'customer',
        'assigned_staff',
    ).annotate(
        unread_staff_count=Count(
            'messages',
            filter=Q(messages__sender__is_staff=False, messages__is_read_by_staff=False),
        )
    )

    if query:
        conversations = conversations.filter(
            Q(customer__email__icontains=query)
            | Q(customer__first_name__icontains=query)
            | Q(customer__last_name__icontains=query)
            | Q(subject__icontains=query)
        )

    return render(
        request,
        'chat/staff_inbox.html',
        {
            'conversations': conversations,
            'customers': User.objects.filter(is_staff=False, is_active=True).order_by('email'),
            'query': query,
        },
    )


@login_required(login_url='authentication:userlogin')
@ensure_csrf_cookie
def conversation_detail(request, conversation_id):
    conversation = get_object_or_404(
        Conversation.objects.select_related('customer', 'assigned_staff'),
        id=conversation_id,
    )

    if not request.user.is_staff and conversation.customer_id != request.user.id:
        return redirect('chat:customer_chat')

    if request.user.is_staff:
        ChatMessage.objects.filter(
            conversation=conversation,
            sender__is_staff=False,
            is_read_by_staff=False,
        ).update(is_read_by_staff=True)
        template_name = 'chat/staff_conversation.html'
    else:
        ChatMessage.objects.filter(
            conversation=conversation,
            sender__is_staff=True,
            is_read_by_customer=False,
        ).update(is_read_by_customer=True)
        template_name = 'chat/customer_chat.html'

    return render(
        request,
        template_name,
        {
            'conversation': conversation,
            'messages': conversation.messages.select_related('sender'),
        },
    )


@login_required(login_url='authentication:userlogin')
def send_message(request, conversation_id):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)

    conversation = get_object_or_404(Conversation, id=conversation_id)
    if not user_can_access_conversation(request.user, conversation):
        return JsonResponse({'error': 'Not allowed'}, status=403)

    body = (request.POST.get('message') or '').strip()
    audio_file = request.FILES.get('audio')

    if not body and not audio_file:
        return JsonResponse({'error': 'Message or audio is required'}, status=400)

    message = create_chat_message(conversation, request.user, body, audio_file=audio_file)
    payload = serialize_chat_message(message)

    channel_layer = get_channel_layer()
    if channel_layer:
        async_to_sync(channel_layer.group_send)(
            f'conversation_{conversation.id}',
            {
                'type': 'chat.message',
                'message': payload,
            },
        )

    return JsonResponse({'message': payload})
