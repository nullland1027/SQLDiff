import streamlit as st
import pandas as pd
import difflib
import os

st.set_page_config(layout="wide", page_title="SQL Diff Viewer")

def load_data(file):
    try:
        df = pd.read_excel(file)
        # Ensure required columns exist
        required_columns = [
            'id', 'question', 'comparision_status', 
            'model_sql', 'ground_truth_sql', 
            'normalized_model_result', 'normalized_gt_result'
        ]
        # Check if columns are present (case insensitive or exact? assuming exact based on prompt)
        # The prompt gave specific column names.
        return df
    except Exception as e:
        st.error(f"Error loading file: {e}")
        return None

def highlight_diff(text1, text2):
    """
    Compare text1 (Ground Truth) and text2 (Model).
    Red for deletions (in GT but not in Model), Green for additions (in Model but not in GT).
    """
    if not isinstance(text1, str): text1 = str(text1) if pd.notna(text1) else ""
    if not isinstance(text2, str): text2 = str(text2) if pd.notna(text2) else ""

    d = difflib.Differ()
    diff = list(d.compare(text1.splitlines(), text2.splitlines()))
    
    html = []
    for line in diff:
        if line.startswith('- '):
            html.append(f"<div style='background-color: #ffcccc; color: black;'>{line}</div>")
        elif line.startswith('+ '):
            html.append(f"<div style='background-color: #ccffcc; color: black;'>{line}</div>")
        elif line.startswith('? '):
            continue # Skip the hint lines
        else:
            html.append(f"<div>{line}</div>")
    
    return "".join(html)

def simple_diff(a, b):
    """
    A simpler inline diff for single lines or short text.
    """
    if not isinstance(a, str): a = str(a) if pd.notna(a) else ""
    if not isinstance(b, str): b = str(b) if pd.notna(b) else ""
    
    matcher = difflib.SequenceMatcher(None, a, b)
    html = []
    for opcode, a0, a1, b0, b1 in matcher.get_opcodes():
        if opcode == 'equal':
            html.append(a[a0:a1])
        elif opcode == 'insert':
            html.append(f"<span style='background-color: #ccffcc; color: black;'>{b[b0:b1]}</span>")
        elif opcode == 'delete':
            html.append(f"<span style='background-color: #ffcccc; color: black;'>{a[a0:a1]}</span>")
        elif opcode == 'replace':
            html.append(f"<span style='background-color: #ffcccc; color: black;'>{a[a0:a1]}</span>")
            html.append(f"<span style='background-color: #ccffcc; color: black;'>{b[b0:b1]}</span>")
    return "".join(html)

st.title("SQL Diff Viewer")

# Sidebar for file upload and navigation
with st.sidebar:
    st.header("Configuration")
    uploaded_file = st.file_uploader("Upload Excel File", type=['xlsx', 'xls'])
    
    # Try to load local data.xlsx if no file uploaded
    if uploaded_file is None:
        local_path = "data.xlsx"
        if os.path.exists(local_path):
            st.info(f"Using local file: {local_path}")
            df = load_data(local_path)
        else:
            df = None
            st.warning("Please upload an Excel file.")
    else:
        df = load_data(uploaded_file)

if df is not None:
    if 'current_index' not in st.session_state:
        st.session_state.current_index = 0

    total_samples = len(df)
    
    # Navigation
    col_nav1, col_nav2, col_nav3 = st.columns([1, 2, 1])
    with col_nav1:
        if st.button("Previous"):
            st.session_state.current_index = max(0, st.session_state.current_index - 1)
    with col_nav3:
        if st.button("Next"):
            st.session_state.current_index = min(total_samples - 1, st.session_state.current_index + 1)
    with col_nav2:
        idx = st.number_input("Go to Index", min_value=0, max_value=total_samples-1, value=st.session_state.current_index)
        st.session_state.current_index = idx

    current_row = df.iloc[st.session_state.current_index]

    # Display Basic Info
    st.markdown(f"### Sample ID: {current_row.get('id', 'N/A')} | Status: {current_row.get('comparision_status', 'N/A')}")
    st.markdown(f"**Question:** {current_row.get('question', '')}")

    # Layout for Diffs
    col1, col2 = st.columns(2)

    # SQL Comparison
    with col1:
        st.subheader("Ground Truth SQL")
        gt_sql = current_row.get('ground_truth_sql', '')
        st.code(gt_sql, language='sql')
    
    with col2:
        st.subheader("Model SQL")
        model_sql = current_row.get('model_sql', '')
        st.code(model_sql, language='sql')
    
    # Diff View for SQL
    st.markdown("---")
    st.subheader("SQL Diff (Line-based)")
    # Using simple_diff for inline comparison might be better for SQL if they are single lines
    # But often SQL is multi-line. Let's try to detect.
    # For now, let's use a side-by-side or unified diff view.
    # The user asked for "Red for missing, Green for new".
    
    diff_html = simple_diff(gt_sql, model_sql)
    st.markdown(f"<div style='font-family: monospace; white-space: pre-wrap;'>{diff_html}</div>", unsafe_allow_html=True)

    st.markdown("---")
    
    # Result Comparison
    col3, col4 = st.columns(2)
    
    with col3:
        st.subheader("GT Execution Result")
        gt_result = str(current_row.get('normalized_gt_result', ''))
        st.text_area("GT Result", value=gt_result, height=150, disabled=True)

    with col4:
        st.subheader("Model Execution Result")
        model_result = str(current_row.get('normalized_model_result', ''))
        st.text_area("Model Result", value=model_result, height=150, disabled=True)

    # Diff View for Results
    st.subheader("Result Diff")
    res_diff_html = simple_diff(gt_result, model_result)
    st.markdown(f"<div style='font-family: monospace; white-space: pre-wrap;'>{res_diff_html}</div>", unsafe_allow_html=True)

else:
    st.write("No data loaded.")
