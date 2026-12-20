from django.contrib.auth.decorators import login_required
from django.shortcuts import render


# 仮のトップページ。手順2で documents の文書一覧に置き換える。
@login_required
def home(request):
    return render(request, 'home.html')
