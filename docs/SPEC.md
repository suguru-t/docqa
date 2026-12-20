# docqa 設計書

文書をアップロードし、その内容についてLLMに質問できるWebアプリ。
Djangoの学習と、ポートフォリオとしての公開を目的とする。

## 1. 目的と前提

- 作者はPythonの経験はあるが、Djangoは初めて。
- 完成後はGitHubで公開し、デプロイする。採用選考でコードを見せ、設計意図を自分の言葉で説明できる状態にする。
- そのため「動くこと」と同じくらい「作者が全コードを理解していること」を重視する。

## 2. 範囲

### 最初のバージョンでやること

- ユーザー登録、ログイン、ログアウト
- テキストファイル（.txt、.md）のアップロード、一覧、削除
- 文書を選んで会話を始め、質問すると回答が返る
- 会話の履歴が保存され、あとから見返せる
- 自分の文書と会話しか見えない

### やらないこと（最初のバージョンでは）

- ベクトル検索や文書の分割。文書の全文をプロンプトに入れる
- 回答のストリーミング表示
- PDFやWordの対応
- 凝ったフロントエンド。Djangoテンプレートと最小限のCSSで作る

## 3. 技術構成

| 項目 | 選択 |
|---|---|
| 言語 | Python（手元に入っている3系の新しい版） |
| フレームワーク | Django（最新の安定版） |
| DB | 手元はSQLite、本番はPostgreSQL |
| 画面 | Djangoテンプレート |
| テスト | Django標準のテスト（`manage.py test`） |
| 依存管理 | `pyproject.toml` |
| 設定値 | 環境変数。手元では `.env` から読む |
| 言語と時刻 | 表示は日本語（`LANGUAGE_CODE = 'ja'`）、日本時間（`TIME_ZONE = 'Asia/Tokyo'`）。DBにはUTCで保存する |
| LLM | Google の Gemini。公式ライブラリ `google-genai` で呼ぶ。モデルは設定値（既定は `gemini-3.5-flash-lite`） |

## 4. ディレクトリ構成

```
docqa/
├── manage.py
├── pyproject.toml
├── .env.example
├── .gitignore
├── README.md
├── CLAUDE.md
├── docs/
│   └── SPEC.md
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── accounts/
│   ├── urls.py
│   ├── views.py
│   └── tests/
├── documents/
│   ├── models.py
│   ├── forms.py
│   ├── urls.py
│   ├── views.py
│   ├── services.py
│   └── tests/
├── chat/
│   ├── models.py
│   ├── forms.py
│   ├── urls.py
│   ├── views.py
│   ├── services.py
│   ├── llm.py
│   └── tests/
└── templates/
    ├── base.html
    ├── accounts/
    ├── documents/
    └── chat/
```

## 5. モデル

### documents.Document

| フィールド | 型 | 備考 |
|---|---|---|
| owner | ForeignKey(User) | on_delete=CASCADE |
| title | CharField(200) | 未入力ならファイル名を使う |
| memo | TextField | 空でもよい。アップロード時に書くひとことメモ（入力は500文字まで） |
| file | FileField | upload_to="documents/" |
| extracted_text | TextField | アップロード時に抽出して保存 |
| created_at | DateTimeField | auto_now_add |

### chat.Conversation

| フィールド | 型 | 備考 |
|---|---|---|
| owner | ForeignKey(User) | on_delete=CASCADE |
| document | ForeignKey(Document) | on_delete=CASCADE |
| created_at | DateTimeField | auto_now_add |

### chat.Message

| フィールド | 型 | 備考 |
|---|---|---|
| conversation | ForeignKey(Conversation) | related_name="messages" |
| role | CharField | choices: user / assistant |
| content | TextField | |
| created_at | DateTimeField | auto_now_add。並び順はこの昇順。同時刻のときは id の順 |

## 6. URLと画面

| URL | メソッド | 内容 |
|---|---|---|
| `/accounts/signup/` | GET, POST | 登録 |
| `/accounts/login/` | GET, POST | ログイン（Django標準のビュー） |
| `/accounts/logout/` | POST | ログアウト |
| `/` | GET | 自分の文書一覧 |
| `/documents/upload/` | GET, POST | アップロード |
| `/documents/<id>/` | GET | 文書の詳細と、その文書の会話一覧 |
| `/documents/<id>/delete/` | POST | 削除 |
| `/documents/<id>/conversations/new/` | POST | 会話を作成してチャット画面へ |
| `/conversations/<id>/` | GET, POST | チャット画面。POSTで質問を送る |

ログインしていない場合は、登録とログイン以外のすべてのURLでログイン画面に移動する。

## 7. 設計の方針

### ビューを薄くする

ビューは入力の受け取り、サービスの呼び出し、表示だけを行う。
処理の中身は各アプリの `services.py` に置く。

- `documents/services.py`: `extract_text(uploaded_file) -> str`
- `chat/services.py`: `ask(conversation, question) -> Message`
  - 質問をMessageとして保存する
  - 文書の全文と過去のやり取りからプロンプトを組み立てる
  - `llm.generate()` を呼ぶ
  - 回答をMessageとして保存して返す

### LLMの呼び出しを一か所に閉じ込める

`chat/llm.py` だけが外部APIを知っている。公開する関数は一つ。

```python
def generate(system: str, messages: list[dict]) -> str:
    """messages は {"role": "user" | "assistant", "content": str} のリスト。"""
```

- 環境変数 `LLM_BACKEND` が `fake` のときは固定の文字列を返す。テストではこれを使う
- `LLM_BACKEND` が `gemini` のときは Gemini を呼ぶ。送った内容は Google 側に会話として保存しない（`store=False`）
- タイムアウトを設定し、失敗したときは独自の例外 `LLMError` を投げる。ビューはそれを受けて画面にエラーを出す

### 他人のデータを見せない

- 取得は必ず `owner=request.user` で絞る（`get_object_or_404(Document, pk=pk, owner=request.user)`）
- 他人のIDを指定した場合は404を返す。403ではなく404にして、存在自体を知らせない

### 入力の上限

- アップロードは1MBまで、拡張子は .txt と .md のみ
- 文字コードは UTF-8 のみ。読めないファイルは、文字化けしたまま保存せずにエラーにする
- `extracted_text` が長すぎる場合は、上限の文字数で切り、切ったことを画面に表示する。上限は設定値にする

### 設定と秘密情報

- `SECRET_KEY`、`DEBUG`、`ALLOWED_HOSTS`、`LLM_BACKEND`、`LLM_API_KEY` は環境変数から読む
- `DATABASE_URL` は、手順5でインターネット上で動かすときに追加する。それまでは SQLite を使う
- `.env` は `.gitignore` に入れる。`.env.example` には名前とダミーの値だけを書く
- APIキーをコード、テスト、コミット履歴に入れない

## 8. テスト

LLMは必ず偽物を使い、テスト中に外部APIを呼ばない。

- accounts: 登録できる。未ログインで `/` を開くとログイン画面に移動する
- documents: アップロードすると `extracted_text` が入る。許可していない拡張子や大きすぎるファイルは拒否される。他人の文書を開くと404になる
- chat: `ask()` を呼ぶと質問と回答の2件のMessageが保存される。プロンプトに文書の本文が含まれる。`LLMError` のとき、質問は残り、画面にエラーが出る。他人の会話を開くと404になる

## 9. 進める順番

各手順は、完了の条件を満たしてから次に進む。

| 手順 | 内容 | 完了の条件 |
|---|---|---|
| 1 | プロジェクト作成、設定を環境変数化、accounts | 登録、ログイン、ログアウトができる |
| 2 | documents のモデル、アップロード、一覧、削除 | 自分の文書だけが一覧に出る。テストが通る |
| 3 | chat のモデルと画面。LLMは偽物 | 質問すると固定の回答が履歴に追加される。テストが通る |
| 4 | `llm.py` に本物のAPIを追加 | 文書の内容に沿った回答が返る |
| 5 | README、デプロイ | 公開URLで動く。READMEに構成と設計意図がある |
| 6 | 追加機能（任意） | 下の一覧から選ぶ |

### 追加機能の候補

- PDFの対応
- 回答のストリーミング表示
- 文書を分割し、質問に関連する部分だけを渡す検索
- Azure App Service へのデプロイ

## 10. READMEに書くこと

- 何をするアプリか（スクリーンショット付き）
- 手元での動かし方
- 構成の説明と、そうした理由（7章の内容を自分の言葉で）
- 工夫した点と、今後やりたいこと
