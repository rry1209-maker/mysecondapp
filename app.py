# app.py

```python
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# 페이지 설정
st.set_page_config(
    page_title="수업 활동 점검 대시보드",
    layout="wide"
)

st.title("📘 수업 활동 점검 대시보드")
st.markdown("학생 활동 CSV를 업로드하면 제출 현황과 보완 필요 학생을 확인할 수 있습니다.")

# CSV 업로드
uploaded_file = st.file_uploader(
    "CSV 파일 업로드",
    type=["csv"]
)

if uploaded_file is not None:

    # CSV 읽기
    df = pd.read_csv(uploaded_file)

    st.success("CSV 파일 업로드 완료")

    # 컬럼 확인용 (디버깅 시 사용)
    # st.write(df.columns)

    # score 숫자 변환
    df['score'] = pd.to_numeric(df['score'], errors='coerce')

    # 필터 영역
    st.sidebar.header("필터")

    class_list = ['전체'] + sorted(df['class'].dropna().unique().tolist())
    selected_class = st.sidebar.selectbox(
        "반 선택",
        class_list
    )

    if selected_class != '전체':
        group_df = df[df['class'] == selected_class]
    else:
        group_df = df

    group_list = ['전체'] + sorted(group_df['group'].dropna().unique().tolist())

    selected_group = st.sidebar.selectbox(
        "모둠 선택",
        group_list
    )

    # 데이터 필터링
    filtered_df = df.copy()

    if selected_class != '전체':
        filtered_df = filtered_df[
            filtered_df['class'] == selected_class
        ]

    if selected_group != '전체':
        filtered_df = filtered_df[
            filtered_df['group'] == selected_group
        ]

    # 지표 계산
    total_students = len(filtered_df)

    submitted_count = len(
        filtered_df[
            filtered_df['submission_status'] == '제출'
        ]
    )

    not_submitted_count = len(
        filtered_df[
            filtered_df['submission_status'] == '미제출'
        ]
    )

    submission_rate = 0

    if total_students > 0:
        submission_rate = (
            submitted_count / total_students
        ) * 100

    average_score = filtered_df['score'].mean()

    # KPI 표시
    st.subheader("📊 핵심 지표")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "전체 학생 수",
        total_students
    )

    col2.metric(
        "제출률",
        f"{submission_rate:.1f}%"
    )

    col3.metric(
        "평균 점수",
        f"{average_score:.1f}" if not pd.isna(average_score) else "데이터 없음"
    )

    col4.metric(
        "미제출 수",
        not_submitted_count
    )

    # 모둠별 평균 점수 그래프
    st.subheader("📈 모둠별 평균 점수")

    group_score = (
        filtered_df
        .groupby('group')['score']
        .mean()
        .reset_index()
    )

    fig, ax = plt.subplots(figsize=(7, 4))

    ax.bar(
        group_score['group'],
        group_score['score']
    )

    ax.set_xlabel('모둠')
    ax.set_ylabel('평균 점수')
    ax.set_title('모둠별 평균 점수')

    st.pyplot(fig)

    # 미제출 학생 목록
    st.subheader("⚠️ 미제출 학생 목록")

    missing_df = filtered_df[
        filtered_df['submission_status'] == '미제출'
    ]

    if len(missing_df) > 0:
        st.dataframe(
            missing_df[
                [
                    'student_id',
                    'class',
                    'group',
                    'submission_status'
                ]
            ]
        )
    else:
        st.info("미제출 학생이 없습니다.")

    # 보완 필요 학생 목록
    st.subheader("🛠️ 보완 필요 학생")

    feedback_df = filtered_df[
        filtered_df['feedback_needed'] == '예'
    ]

    if len(feedback_df) > 0:
        st.dataframe(
            feedback_df[
                [
                    'student_id',
                    'class',
                    'group',
                    'score',
                    'feedback_needed'
                ]
            ]
        )
    else:
        st.info("보완 필요 학생이 없습니다.")

    # 회의용 요약
    st.subheader("📝 회의용 요약")

    summary = f"""
    전체 학생 수는 {total_students}명입니다.
    제출률은 {submission_rate:.1f}%이며,
    평균 점수는 {average_score:.1f}점입니다.
    미제출 학생 수는 {not_submitted_count}명입니다.
    """

    st.text_area(
        "요약 내용",
        summary,
        height=120
    )

else:
    st.info("CSV 파일을 업로드해주세요.")
```

---

# requirements.txt

```txt
streamlit
pandas
matplotlib
```

---

# 실행 방법

```bash
streamlit run app.py
```

---

# CSV 컬럼 형식

```text
student_id
class
group
student_name
activity_name
submission_status
score
feedback_needed
```

예시 값:

* submission_status → 제출 / 미제출
* feedback_needed → 예 / 아니오
