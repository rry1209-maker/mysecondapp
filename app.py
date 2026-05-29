import streamlit as st
import pandas as pd

# 1. 페이지 설정 (조용하고 전문적인 스타일)
st.set_page_config(page_title="수업 활동 점검 대시보드", layout="wide")

st.title("📊 수업 활동 점검 대시보드")
st.markdown("교과협의회 및 학생 피드백 준비를 위한 결과 분석 툴입니다. **(개인정보 보호를 위해 학생 이름이 포함된 민감한 파일은 업로드에 주의해주세요)**")

# 2. 파일 업로드 기능
uploaded_file = st.file_uploader("활동 결과 CSV 파일을 업로드하세요", type=['csv'])

if uploaded_file is not None:
    # 데이터 불러오기
    df = pd.read_csv(uploaded_file)
    
    # 3. 사이드바 필터 (반/모둠 선택)
    st.sidebar.header("🔍 필터 옵션")
    selected_class = st.sidebar.selectbox("반을 선택하세요", ["전체"] + list(df['class'].unique()))
    selected_group = st.sidebar.selectbox("모둠을 선택하세요", ["전체"] + list(df['group'].unique()))
    
    # 필터 적용
    filtered_df = df.copy()
    if selected_class != "전체":
        filtered_df = filtered_df[filtered_df['class'] == selected_class]
    if selected_group != "전체":
        filtered_df = filtered_df[filtered_df['group'] == selected_group]

    # 4. 핵심 지표 계산 (제출률, 평균, 미제출 수)
    total_students = len(filtered_df)
    submitted_count = len(filtered_df[filtered_df['submitted'] == 'O'])
    submission_rate = (submitted_count / total_students) * 100 if total_students > 0 else 0
    avg_score = filtered_df[filtered_df['submitted'] == 'O']['score'].mean()
    missing_count = total_students - submitted_count

    # 지표 표시 (컬럼 분할)
    col1, col2, col3 = st.columns(3)
    col1.metric("📌 제출률", f"{submission_rate:.1f}%")
    col2.metric("📈 평균 점수", f"{avg_score:.1f}점" if pd.notna(avg_score) else "데이터 없음")
    col3.metric("⚠️ 미제출 학생 수", f"{missing_count}명")

    st.markdown("---")

    # 5. 데이터 시각화 및 목록 (두 개의 단으로 구성)
    chart_col, list_col = st.columns(2)
    
    with chart_col:
        st.subheader("모둠별 평균 점수")
        if not filtered_df.empty:
            group_avg = filtered_df[filtered_df['submitted'] == 'O'].groupby('group')['score'].mean()
            st.bar_chart(group_avg)

    with list_col:
        st.subheader("🚨 미제출 및 보완 필요 학생")
        # 제출하지 않았거나 점수가 특정 기준(예: 60점) 미만인 학생 필터링
        needs_help = filtered_df[(filtered_df['submitted'] == 'X') | (filtered_df['score'] < 60)]
        # 이름 대신 학번 위주로 표시 옵션
        st.dataframe(needs_help[['student_id', 'group', 'submitted', 'score']], use_container_width=True)

else:
    st.info("데이터 확인을 위해 위에서 CSV 파일을 업로드해주세요.")
