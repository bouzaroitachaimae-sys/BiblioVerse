from django import forms
from django.utils import timezone
from .models import Rental


class RentalForm(forms.ModelForm):
    class Meta:
        model   = Rental
        fields  = ['start_date','end_date']
        widgets = {
            'start_date': forms.DateInput(attrs={'type':'date','class':'form-control'}),
            'end_date':   forms.DateInput(attrs={'type':'date','class':'form-control'}),
        }

    def __init__(self, *args, book=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.book = book
        today = timezone.now().date().isoformat()
        self.fields['start_date'].widget.attrs['min'] = today
        self.fields['end_date'].widget.attrs['min']   = today

    def clean(self):
        cleaned = super().clean()
        start   = cleaned.get('start_date')
        end     = cleaned.get('end_date')
        today   = timezone.now().date()
        if start and start < today:
            self.add_error('start_date', 'La date de début ne peut pas être dans le passé.')
        if start and end and end <= start:
            self.add_error('end_date', 'La date de retour doit être après la date de début.')
        return cleaned
