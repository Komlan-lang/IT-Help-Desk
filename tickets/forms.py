from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Ticket, TicketUpdate, Profile

class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ['title', 'description', 'category', 'priority', 'location']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = 'form-select'
            else:
                field.widget.attrs['class'] = 'form-control'


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(max_length=150, required=True)
    last_name = forms.CharField(max_length=150, required=True)
    email = forms.EmailField(required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email')


class TicketManageForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ['status', 'assigned_to', 'resolution']
        labels = {'resolution': 'Resolution notes'}
        widgets = {
            'resolution': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Describe the fix or any steps the user should take. Required when marking Resolved.',
            })
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assigned = self.fields['assigned_to']
        assigned.queryset = User.objects.filter(groups__name='Technician')
        assigned.label_from_instance = lambda u: u.get_full_name() or u.username
        assigned.empty_label = 'Unassigned'
        assigned.label = 'Assigned to'
        for field in self.fields.values():
            if isinstance(field.widget, forms.Textarea):
                field.widget.attrs['class'] = 'form-control'
            else:
                field.widget.attrs['class'] = 'form-select'

    def clean(self):
        cleaned = super().clean()
        status = cleaned.get('status')
        resolution = (cleaned.get('resolution') or '').strip()
        if status == 'resolved' and not resolution:
            self.add_error('resolution', 'Please add resolution notes before marking this ticket Resolved.')
        return cleaned


class TicketUpdateForm(forms.ModelForm):
    class Meta:
        model = TicketUpdate
        fields = ['note']
        labels = {'note': 'Reply to the user'}
        widgets = {
            'note': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        }



class TicketReplyForm(forms.ModelForm):
    class Meta:
        model = TicketUpdate
        fields = ['note']
        labels = {'note': 'Add a reply or more information'}
        widgets = {
            'note': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        }


class UserDetailsForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['photo', 'phone', 'department']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'

    def clean_photo(self):
        photo = self.cleaned_data.get('photo')
        if photo and hasattr(photo, 'content_type') and photo.size > 2 * 1024 * 1024:
            raise forms.ValidationError('Please choose an image smaller than 2 MB.')
        return photo