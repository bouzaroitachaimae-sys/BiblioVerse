from django import forms
from .models import Book, Review


class BookForm(forms.ModelForm):
    class Meta:
        model  = Book
        fields = ['title','author','category','description','cover_image','isbn','pages','language','price_per_day','is_available','is_featured']
        widgets = {
            'title':         forms.TextInput(attrs={'class':'form-control','placeholder':'Titre du livre'}),
            'author':        forms.TextInput(attrs={'class':'form-control','placeholder':"Nom de l'auteur"}),
            'category':      forms.Select(attrs={'class':'form-control'}),
            'description':   forms.Textarea(attrs={'class':'form-control','rows':4}),
            'isbn':          forms.TextInput(attrs={'class':'form-control','placeholder':'978-...'}),
            'pages':         forms.NumberInput(attrs={'class':'form-control'}),
            'language':      forms.TextInput(attrs={'class':'form-control'}),
            'price_per_day': forms.NumberInput(attrs={'class':'form-control','step':'0.5'}),
            'cover_image':   forms.ClearableFileInput(attrs={'class':'form-control','accept':'image/*'}),
        }


class ReviewForm(forms.ModelForm):
    class Meta:
        model  = Review
        fields = ['rating','title','body']
        widgets = {
            'rating': forms.Select(choices=[(i,f'{i} étoile{"s" if i>1 else ""}') for i in range(1,6)], attrs={'class':'form-control'}),
            'title':  forms.TextInput(attrs={'class':'form-control','placeholder':'Résumez votre avis'}),
            'body':   forms.Textarea(attrs={'class':'form-control','rows':3,'placeholder':'Votre commentaire...'}),
        }
