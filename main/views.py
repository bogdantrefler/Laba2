from django.shortcuts import render

def home(request):
    context = {
        'title': 'Головна сторінка',
        'content': 'Ласкаво просимо! Оберіть сторінку нижче.',
        'is_home': True,
    }
    return render(request, 'main/index.html', context)

def about(request):
    context = {
        'title': 'Про нас',
        'content': 'Це сторінка "Про нас".',
        'is_home': False,
    }
    return render(request, 'main/index.html', context)

def contacts(request):
    context = {
        'title': 'Контакти',
        'content': 'Це сторінка "Контакти".',
        'is_home': False,
    }
    return render(request, 'main/index.html', context)