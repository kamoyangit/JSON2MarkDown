import streamlit as st
import json

def format_value(value):
    """
    値をMarkdownに適した形式（コードブロックなど）にフォーマットするヘルパー関数
    """
    if value is None:
        return "`null`"
    if isinstance(value, bool):
        return f"`{str(value).lower()}`"
    if isinstance(value, str):
        # Markdownの特殊文字を持つ可能性があるため、そのまま文字列として返す
        return value
    if isinstance(value, (list, dict)) and not value:
        # 空のリストや辞書の場合
        return "`[]`" if isinstance(value, list) else "`{}`"
    return str(value)

def json_to_markdown(data, indent_level=0):
    """
    Pythonの辞書やリストを再帰的にMarkdown形式の文字列に変換するメイン関数
    """
    markdown_str = ""
    # インデントは半角スペース2つ x 階層レベル
    indent = "  " * indent_level

    if isinstance(data, dict):
        for key, value in data.items():
            # 値が空でない辞書やリストの場合は、キーの下にネストして表示
            if isinstance(value, (dict, list)) and value:
                markdown_str += f"{indent}- **{key}**:\n"
                markdown_str += json_to_markdown(value, indent_level + 1)
            else:
                # プリミティブな値や空のリスト/辞書は同じ行に表示
                markdown_str += f"{indent}- **{key}**: {format_value(value)}\n"

    elif isinstance(data, list):
        for item in data:
            # リストの要素が空でない辞書やリストの場合は、ネストして表示
            if isinstance(item, (dict, list)) and item:
                markdown_str += f"{indent}-\n"
                markdown_str += json_to_markdown(item, indent_level + 1)
            else:
                # プリミティブな値や空のリスト/辞書は同じ行に表示
                markdown_str += f"{indent}- {format_value(item)}\n"
    
    return markdown_str

# --- Streamlit アプリケーションのUI ---

# ページの基本設定
st.set_page_config(layout="wide", page_title="JSON to Markdown Converter")

st.title("JSON to Markdown 変換ツール 📝")

st.markdown("""
このアプリケーションは、JSON形式のテキストデータを人間が読みやすいMarkdown形式に変換します。
左側のテキストエリアにJSONデータを入力（または貼り付け）し、「変換実行」ボタンをクリックしてください。
右側に変換されたMarkdownが表示されます。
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

# 2カラムレイアウトを作成
col1, col2 = st.columns(2, gap="large")

with col1:
    st.subheader("JSON 入力")
    json_input = st.text_area(
        "ここにJSONデータを貼り付けてください",
        value=sample_json,
        height=500,
        key="json_input_area"
    )

with col2:
    st.subheader("Markdown 出力")
    
    # 変換ボタンが押されたら処理を実行
    if st.button("変換実行", type="primary", use_container_width=True):
        if json_input:
            try:
                # 1. JSON文字列をPythonオブジェクトにパース
                data = json.loads(json_input)
                # 2. Markdownに変換
                markdown_output = json_to_markdown(data)

                # 3. 結果を2つの形式で表示
                st.markdown("##### レンダリング結果")
                st.markdown(markdown_output, help="Markdownとしてレンダリングされた表示です。")
                
                st.markdown("---")

                st.markdown("##### Markdownソース (コピー用)")
                st.code(markdown_output, language='markdown', help="コピーして使えるMarkdownのソースコードです。")

            except json.JSONDecodeError:
                st.error("❌ 無効なJSON形式です。入力データを確認してください。")
            except Exception as e:
                st.error(f"予期せぬエラーが発生しました: {e}")
        else:
            st.warning("⚠️ JSONデータを入力してください。")

st.markdown("---")
st.info("Created with ❤️ using Streamlit.")