from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from .forms import TicketForm, RegisterForm, TicketManageForm, TicketUpdateForm, TicketReplyForm
from .models import Ticket
from .permissions import technician_required
from django.db.models import Q
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from .forms import TicketForm, RegisterForm, TicketManageForm, TicketUpdateForm, TicketReplyForm, UserDetailsForm, ProfileForm
from .models import Ticket, Profile
from .permissions import technician_required, is_technician


# Create your views here.

def home(request):
    return render(request, 'tickets/home.html')


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'registration/register.html', {'form': form})


@login_required
def dashboard(request):
    tickets = filter_tickets(request, request.user.tickets.all())
    context = {'tickets': tickets}
    context.update(filter_context(request))
    return render(request, 'tickets/dashboard.html', context)


@login_required
def ticket_create(request):
    if request.method == 'POST':
        form = TicketForm(request.POST)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.created_by = request.user
            ticket.save()
            messages.success(request, 'Your ticket was submitted.')
            return redirect('dashboard')
    else:
        form = TicketForm()
    return render(request, 'tickets/ticket_form.html', {'form': form})


@login_required
def ticket_detail(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk, created_by=request.user)

    if request.method == 'POST':
        if ticket.status == 'closed':
            messages.error(request, 'This ticket is closed, so replies are turned off.')
            return redirect('ticket_detail', pk=ticket.pk)
        form = TicketReplyForm(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.ticket = ticket
            reply.author = request.user
            reply.save()
            messages.success(request, 'Your reply was added.')
            return redirect('ticket_detail', pk=ticket.pk)
    else:
        form = TicketReplyForm()

    return render(request, 'tickets/ticket_detail.html', {'ticket': ticket, 'reply_form': form,})


@login_required
def ticket_edit(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk, created_by=request.user)

    if ticket.status != 'open':
        messages.error(request, 'This ticket can no longer be edited because work has started.')
        return redirect('ticket_detail', pk=ticket.pk)

    if request.method == 'POST':
        form = TicketForm(request.POST, instance=ticket)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your ticket was updated.')
            return redirect('ticket_detail', pk=ticket.pk)
    else:
        form = TicketForm(instance=ticket)

    return render(request, 'tickets/ticket_form.html', {
        'form': form,
        'heading': 'Edit Ticket',
        'button': 'Save changes',
    })


@technician_required
def tech_dashboard(request):
    tickets = filter_tickets(
        request,
        Ticket.objects.select_related('created_by', 'assigned_to'),
        search_people=True,
    )
    context = {'tickets': tickets}
    context.update(filter_context(request))
    return render(request, 'tickets/tech_dashboard.html', context)



@technician_required
def tech_ticket_detail(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    manage_form = TicketManageForm(instance=ticket)
    note_form = TicketUpdateForm()

    if request.method == 'POST':
        if 'save_ticket' in request.POST:
            manage_form = TicketManageForm(request.POST, instance=ticket)
            if manage_form.is_valid():
                manage_form.save()
                messages.success(request, 'Ticket updated.')
                return redirect('tech_ticket_detail', pk=ticket.pk)
        elif 'add_note' in request.POST:
            note_form = TicketUpdateForm(request.POST)
            if note_form.is_valid():
                update = note_form.save(commit=False)
                update.ticket = ticket
                update.author = request.user
                update.save()
                messages.success(request, 'Note added.')
                return redirect('tech_ticket_detail', pk=ticket.pk)

    return render(request, 'tickets/tech_ticket_detail.html', {
        'ticket': ticket,
        'manage_form': manage_form,
        'note_form': note_form,
    })

def filter_tickets(request, queryset, search_people=False):
    q = request.GET.get('q', '').strip()
    status = request.GET.get('status', '')
    category = request.GET.get('category', '')
    priority = request.GET.get('priority', '')

    if q:
        search = Q(title__icontains=q) | Q(description__icontains=q)
        if search_people:
            search |= (
                Q(created_by__first_name__icontains=q)
                | Q(created_by__last_name__icontains=q)
                | Q(created_by__username__icontains=q)
            )
        queryset = queryset.filter(search)
    if status:
        queryset = queryset.filter(status=status)
    if category:
        queryset = queryset.filter(category=category)
    if priority:
        queryset = queryset.filter(priority=priority)
    return queryset


def filter_context(request):
    filters = {
        'q': request.GET.get('q', '').strip(),
        'status': request.GET.get('status', ''),
        'category': request.GET.get('category', ''),
        'priority': request.GET.get('priority', ''),
    }
    return {
        'filters': filters,
        'has_filters': any(filters.values()),
        'status_choices': Ticket.STATUS_CHOICES,
        'category_choices': Ticket.CATEGORY_CHOICES,
        'priority_choices': Ticket.PRIORITY_CHOICES,
    }



@login_required
def profile_edit(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        user_form = UserDetailsForm(request.POST, instance=request.user)
        profile_form = ProfileForm(request.POST, request.FILES, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile was updated.')
            return redirect('profile_edit')
    else:
        user_form = UserDetailsForm(instance=request.user)
        profile_form = ProfileForm(instance=profile)

    return render(request, 'tickets/profile_edit.html', {
        'user_form': user_form,
        'profile_form': profile_form,
    })


@login_required
def profile_view(request, pk):
    person = get_object_or_404(User, pk=pk)
    if person != request.user and not is_technician(request.user):
        raise PermissionDenied
    Profile.objects.get_or_create(user=person)
    return render(request, 'tickets/profile_view.html', {
        'person': person,
        'person_is_technician': is_technician(person),
    })