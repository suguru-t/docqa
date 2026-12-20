from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import redirect, render


# 仮のトップページ。手順2で documents の文書一覧に置き換える。
@login_required
def home(request):
    return render(request, 'home.html')


def signup(request):
    if request.method == 'POST':
        # 送信された内容を入れてフォームを作る
        form = UserCreationForm(request.POST)
        if form.is_valid():
            # ユーザーを保存し、そのままログイン状態にしてトップへ移動する
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        # 初めて開いたときは、空のフォームを作る
        form = UserCreationForm()

    # 初めて開いたときと、入力に誤りがあったときは、フォームを表示する
    return render(request, 'accounts/signup.html', {'form': form})
