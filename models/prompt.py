import json
import os

PROMPT_DIR = "prompts"

def list_prompt_files():
    """promptsディレクトリ内のJSONファイル一覧を返す"""
    if not os.path.exists(PROMPT_DIR):
        os.makedirs(PROMPT_DIR)
    return [f for f in os.listdir(PROMPT_DIR) if f.endswith(".json")]

def select_or_create_prompt():
    """既存JSONの選択 or 新規作成"""
    files = list_prompt_files()

    if files:
        print("=== 利用可能なプロンプトファイル ===")
        for i, f in enumerate(files, 1):
            print(f"{i}. {f}")
        print(f"{len(files)+1}. 新規作成")
        choice = input("番号で選んでください: ")

        try:
            idx = int(choice)
            if 1 <= idx <= len(files):
                return os.path.join(PROMPT_DIR, files[idx - 1])
            elif idx == len(files) + 1:
                return create_prompt()
        except:
            pass

    # ファイルがなかった or 入力が無効だったら新規作成
    return create_prompt()


# プロンプトの存在確認と読み込み関数
def load_prompt(prompt_file):
    """プロンプトJSONを読み込む（なければ空リスト）"""
    if not os.path.exists(prompt_file):
        return []
    with open(prompt_file, encoding="utf-8") as f:
        return json.load(f)

# 保存するプロンプトJSONをpretty出力する関数
def save_prompt(prompt_file, data):
    """プロンプトJSONを保存（pretty出力）"""
    with open(prompt_file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# json形式のプロンプト追加処理
def add_prompt(prompt_file, id, content):
    """プロンプトを新規追加（重複IDチェックあり）"""
    prompts = load_prompt(prompt_file)
    if any(p["id"] == id for p in prompts):
        raise ValueError(f"ID '{id}' はすでに存在します")
    prompts.append({"id": id, "content": content})
    save_prompt(prompt_file, prompts)


def edit_prompt(prompt_file, id, new_content):
    """既存プロンプトを編集"""
    prompts = load_prompt(prompt_file)
    found = False
    for p in prompts:
        if p["id"] == id:
            p["content"] = new_content
            found = True
            break
    if not found:
        raise ValueError(f"ID '{id}' が見つかりません")
    save_prompt(prompt_file, prompts)

def delete_prompt(prompt_file, id):
    """プロンプトを削除"""
    prompts = load_prompt(prompt_file)
    new_prompts = [p for p in prompts if p["id"] != id]
    if len(prompts) == len(new_prompts):
        raise ValueError(f"ID '{id}' が見つかりません")
    save_prompt(prompt_file, new_prompts)

def compose_prompt(prompt_file, ids=None, separator="\n"):
    """プロンプトを統合して1つのsystemメッセージにする"""
    prompts = load_prompt(prompt_file)
    if ids:
        selected = [p["content"] for p in prompts if p["id"] in ids]
    else:
        selected = [p["content"] for p in prompts]
    return separator.join(selected)

# 空のプロンプトファイルを作成
def create_prompts(file_name):
    """空のJSONファイルを作る（既にある場合はスキップ）"""
    file = f"{file_name}.json"
    if not os.path.exists(file):
        save_prompt(file, [])
    return file  # prompt_fileとして返す

# あたらしいプロンプトの作成
def create_prompt(prompt_file, content):
    """IDを自動採番して新しいプロンプトを追加"""
    prompts = load_prompt(prompt_file)

    # IDを番号として扱って最大値を探す（数値ID前提）
    existing_ids = [
        int(p["id"]) for p in prompts
        if p["id"].isdigit()
    ]
    next_id = str(max(existing_ids, default=0) + 1)
    prompts.append({"id": next_id, "content": content})
    save_prompt(prompt_file, prompts)
    print(f"追加されたID: {next_id}")

