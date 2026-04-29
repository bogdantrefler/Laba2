from django import forms
from django.contrib.auth.models import User
from .models import Rating, Subscriber

class RatingForm(forms.ModelForm):
    score = forms.ChoiceField(
        choices=[(i, f'{i} ⭐') for i in range(1, 6)],
        widget=forms.RadioSelect,
        label='Оцінка'
    )

    class Meta:
        model = Rating
        fields = ['name', 'score', 'comment']
        labels = {
            'name': 'Ваше ім\'я',
            'comment': 'Коментар',
        }
        widgets = {
            'comment': forms.Textarea(attrs={'rows': 3}),
        }

class SubscriberForm(forms.ModelForm):
    class Meta:
        model = Subscriber
        fields = ['name', 'email']
        labels = {
            'name': 'Ваше ім\'я',
            'email': 'Email адреса',
        }

class RegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, label='Пароль')
    password2 = forms.CharField(widget=forms.PasswordInput, label='Повторіть пароль')

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']
        labels = {
            'username': 'Логін',
            'email': 'Email',
            'first_name': 'Ім\'я',
            'last_name': 'Прізвище',
        }

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get('password') != cleaned_data.get('password2'):
            raise forms.ValidationError('Паролі не співпадають!')
        return cleaned_data

class LoginForm(forms.Form):
    username = forms.CharField(label='Логін')
    password = forms.CharField(widget=forms.PasswordInput, label='Пароль')

class ResetRequestForm(forms.Form):
    email = forms.EmailField(label='Ваш Email')

class ResetCodeForm(forms.Form):
    code = forms.CharField(max_length=6, label='Код з листа')
    new_password = forms.CharField(widget=forms.PasswordInput, label='Новий пароль')
    new_password2 = forms.CharField(widget=forms.PasswordInput, label='Повторіть пароль')

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get('new_password') != cleaned_data.get('new_password2'):
            raise forms.ValidationError('Паролі не співпадають!')
        return cleaned_data