from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.password_validation import validate_password
from .models import User


class LoginForm(forms.Form):
    username = forms.CharField(widget=forms.TextInput(attrs={'class':'form-control','placeholder':"Nom d'utilisateur"}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class':'form-control','placeholder':'Mot de passe'}))


class RegisterForm(UserCreationForm):
    email      = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class':'form-control'}))
    first_name = forms.CharField(required=True,  widget=forms.TextInput(attrs={'class':'form-control'}))
    last_name  = forms.CharField(required=True,  widget=forms.TextInput(attrs={'class':'form-control'}))

    class Meta:
        model  = User
        fields = ['username','first_name','last_name','email','password1','password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields.values():
            f.widget.attrs.setdefault('class','form-control')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


class ProfileEditForm(forms.ModelForm):
    class Meta:
        model  = User
        fields = ['first_name','last_name','email','phone','bio','avatar']
        widgets = {
            'first_name': forms.TextInput(attrs={'class':'form-control'}),
            'last_name':  forms.TextInput(attrs={'class':'form-control'}),
            'email':      forms.EmailInput(attrs={'class':'form-control'}),
            'phone':      forms.TextInput(attrs={'class':'form-control','placeholder':'+212 6...'}),
            'bio':        forms.Textarea(attrs={'class':'form-control','rows':3,'placeholder':'Parlez de vous...'}),
            'avatar':     forms.ClearableFileInput(attrs={'class':'form-control','accept':'image/*'}),
        }


class ChangePasswordForm(forms.Form):
    old_password = forms.CharField(
        label='Mot de passe actuel',
        widget=forms.PasswordInput(attrs={'class':'form-control'}),
    )
    new_password = forms.CharField(
        label='Nouveau mot de passe',
        validators=[validate_password],
        widget=forms.PasswordInput(attrs={'class':'form-control'}),
    )
    confirm_password = forms.CharField(
        label='Confirmer le nouveau mot de passe',
        widget=forms.PasswordInput(attrs={'class':'form-control'}),
    )

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('new_password')
        p2 = cleaned.get('confirm_password')
        if p1 and p2 and p1 != p2:
            self.add_error('confirm_password', 'Les mots de passe ne correspondent pas.')
        return cleaned


class PasswordResetRequestForm(forms.Form):
    email = forms.EmailField(
        label='Adresse email',
        widget=forms.EmailInput(attrs={'class':'form-control','placeholder':'votre@email.com'}),
    )


class PasswordResetConfirmForm(forms.Form):
    password  = forms.CharField(
        label='Nouveau mot de passe',
        validators=[validate_password],
        widget=forms.PasswordInput(attrs={'class':'form-control','placeholder':'Nouveau mot de passe'}),
    )
    password2 = forms.CharField(
        label='Confirmer',
        widget=forms.PasswordInput(attrs={'class':'form-control','placeholder':'Confirmer'}),
    )

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('password') != cleaned.get('password2'):
            self.add_error('password2','Les mots de passe ne correspondent pas.')
        return cleaned


class AdminMessageForm(forms.Form):
    """Admin sends a message to a user via notification."""
    message = forms.CharField(
        label='Message',
        widget=forms.Textarea(attrs={'class':'form-control','rows':4,'placeholder':'Votre message à cet utilisateur...'}),
    )
    notif_type = forms.ChoiceField(
        label='Type',
        choices=[('info','Information'),('success','Succès'),('warning','Avertissement'),('error','Erreur')],
        widget=forms.Select(attrs={'class':'form-control'}),
    )


class ReplyForm(forms.Form):
    """User replies to a notification message."""
    reply = forms.CharField(
        label='Votre réponse',
        widget=forms.Textarea(attrs={'class':'form-control','rows':3,'placeholder':'Votre réponse...'}),
    )
