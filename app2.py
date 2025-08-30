import streamlit as st
import json

# --- 変換ロジック (変更なし) ---

def format_value(value):
    """
    値をMarkdownに適した形式（コードブロックなど）にフォーマットするヘルパー関数
    """
    if value is None:
        return "`null`"
    if isinstance(value, bool):
        return f"`{str(value).lower()}`"
    if isinstance(value, str):
        return value
    if isinstance(value, (list, dict)) and not value:
        return "`[]`" if isinstance(value, list) else "`{}`"
    return str(value)

def json_to_markdown(data, indent_level=0):
    """
    Pythonの辞書やリストを再帰的にMarkdown形式の文字列に変換するメイン関数
    """
    markdown_str = ""
    indent = "  " * indent_level

    if isinstance(data, dict):
        for key, value in data.items():
            if isinstance(value, (dict, list)) and value:
                markdown_str += f"{indent}- **{key}**:\n"
                markdown_str += json_to_markdown(value, indent_level + 1)
            else:
                markdown_str += f"{indent}- **{key}**: {format_value(value)}\n"

    elif isinstance(data, list):
        for item in data:
            if isinstance(item, (dict, list)) and item:
                markdown_str += f"{indent}-\n"
                markdown_str += json_to_markdown(item, indent_level + 1)
            else:
                markdown_str += f"{indent}- {format_value(item)}\n"
    
    return markdown_str

# --- Streamlit アプリケーションのUI ---

# ページの基本設定
st.set_page_config(layout="wide", page_title="JSON to Markdown Converter")

st.title("JSON to Markdown 変換ツール 📝")

st.markdown("""
このアプリケーションは、JSON形式のテキストデータを人間が読みやすいMarkdown形式に変換します。
ファイルをアップロードするか、左側のテキストエリアにJSONデータを入力して「変換実行」ボタンをクリックしてください。
""")

# サンプルとして表示するJSONデータ
sample_json = """
{
  "project_name": "Streamlit App",
  "version": "1.0.0",
  "author": {
    "name": "AI Assistant",
    "contact": null
  },
  "is_active": true,
  "dependencies": [
    "streamlit",
    "pandas"
  ],
  "configuration": {
    "theme": "dark",
    "port": 8501,
    "features": [
      {
        "name": "File Uploader",
        "enabled": true
      },
      {
        "name": "Data Visualizer",
        "enabled": false
      }
    ]
  },
  "empty_list": [],
  "empty_object": {}
}
"""

# --- セッションステートの初期化 ---
# アプリの再実行時にテキストエリアの内容を保持するために使用
if 'json_input' not in st.session_state:
    st.session_state.json_input = sample_json

# --- 2カラムレイアウト ---
col1, col2 = st.columns(2, gap="large")

with col1:
    st.subheader("JSON 入力")
    
    # --- 機能追加①: ファイルアップローダー ---
    st.markdown("##### 1. ファイルをアップロード (任意)")
    uploaded_file = st.file_uploader(
        "JSONファイルを選択してください",
        type=['json'],
        help="アップロードすると、下のテキストエリアの内容が上書きされます。"
    )

    # アップロードされたファイルがあれば、その内容をセッションステートに格納
    if uploaded_file is not None:
        try:
            # バイトデータをUTF-8文字列にデコード
            string_data = uploaded_file.getvalue().decode("utf-8")
            st.session_state.json_input = string_data
            st.success("ファイルを読み込みました！")
        except Exception as e:
            st.error(f"ファイルの読み込み中にエラーが発生しました: {e}")

    st.markdown("##### 2. JSONを編集・貼り付け")
    # テキストエリアの値をセッションステートと同期させる
    json_input = st.text_area(
        "ここにJSONデータを貼り付けてください",
        value=st.session_state.json_input,
        height=400,
        key="json_input_area"
    )
    # ユーザーが編集した内容をセッションステートに反映
    st.session_state.json_input = json_input


with col2:
    st.subheader("Markdown 出力")
    
    # 変換ボタン
    if st.button("変換実行", type="primary", use_container_width=True):
        if st.session_state.json_input:
            try:
                # 1. JSON文字列をPythonオブジェクトにパース
                data = json.loads(st.session_state.json_input)
                # 2. Markdownに変換
                markdown_output = json_to_markdown(data)

                # --- 出力エリア ---
                output_placeholder = st.empty()
                with output_placeholder.container():
                    st.markdown("##### レンダリング結果")
                    st.markdown(markdown_output, help="Markdownとしてレンダリングされた表示です。")
                    
                    st.markdown("---")

                    st.markdown("##### Markdownソース (コピー用)")
                    st.code(markdown_output, language='markdown')
                    
                    st.markdown("---")

                    # --- 機能追加②: ダウンロードボタン ---
                    st.download_button(
                        label="📄 Markdownをダウンロード",
                        data=markdown_output.encode('utf-8'), # 文字列をバイトにエンコード
                        file_name='converted.md',
                        mime='text/markdown',
                        use_container_width=True
                    )

            except json.JSONDecodeError:
                st.error("❌ 無効なJSON形式です。入力データを確認してください。")
            except Exception as e:
                st.error(f"予期せぬエラーが発生しました: {e}")
        else:
            st.warning("⚠️ JSONデータを入力してください。")

st.markdown("---")
st.info("Created with ❤️ using Streamlit.")