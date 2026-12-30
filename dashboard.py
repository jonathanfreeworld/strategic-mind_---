
import streamlit as st

from agents import Runner

from app.agents import strategic_mind

from app.database import (
    initialize_database,
    save_decision,
    get_recent_decisions,
    get_decision,
    update_decision,
    delete_decision,
)


# ==========================================
# 1. 기본 설정
# ==========================================

st.set_page_config(
    page_title="STRATEGIC MIND",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

initialize_database()


# ==========================================
# 2. 세션 상태 초기화
# ==========================================

if "report" not in st.session_state:
    st.session_state.report = None

if "report_question" not in st.session_state:
    st.session_state.report_question = None


# ==========================================
# 3. 사이드바
# ==========================================

st.sidebar.title("🧠 STRATEGIC MIND")

st.sidebar.caption(
    "Strategic Intelligence & Decision System"
)

st.sidebar.divider()

page = st.sidebar.radio(
    "메뉴",
    [
        "통합 전략 분석",
        "의사결정 기록 관리",
        "시스템 정보",
    ],
)

st.sidebar.divider()

st.sidebar.caption("STRATEGIC MIND v0.2")


# ==========================================
# 4. 통합 전략 분석
# ==========================================

if page == "통합 전략 분석":

    st.title("🧠 STRATEGIC MIND")

    st.subheader("Strategic Intelligence Dashboard")

    st.write(
        "사업, 시장, 파트너, 재무 및 미래 전략을 "
        "통합적으로 분석합니다."
    )

    modules = [
        "Integrated Decision",
        "People & Partnership",
        "Market Intelligence",
        "Business & Finance",
        "Risk Analysis",
        "Future & Strategy",
    ]

    selected = st.selectbox(
        "분석 모듈 선택",
        modules,
    )

    st.divider()

    st.subheader("분석 요청")

    question = st.text_area(
        "분석할 내용을 입력하세요.",
        height=200,
        placeholder="""
예시:

새로운 사업 파트너와 공동사업을 시작하려 한다.

상대방은 업계 경력이 많지만
재무 상태와 실제 경영 능력은 확인되지 않았다.

협업의 타당성과 위험을 분석하라.
        """,
    )

    if st.button(
        "🚀 전략 분석 실행",
        type="primary",
        use_container_width=True,
    ):

        if not question.strip():

            st.warning("분석할 내용을 입력하세요.")

        else:

            prompt = f"""
선택한 분석 모듈: {selected}

사용자 분석 요청:
{question}

STRATEGIC MIND의 분석 원칙에 따라
근거 중심으로 분석하라.

사실과 추정을 구분하고,
주요 위험과 반대 논리를 검토하라.
"""

            try:

                with st.spinner(
                    "6개 전문 분석 모듈을 활용하여 분석 중..."
                ):

                    result = Runner.run_sync(
                        strategic_mind,
                        input=prompt,
                        max_turns=20,
                    )

                    report = str(result.final_output)

                    save_decision(
                        question=question,
                        analysis=report,
                    )

                    st.session_state.report = report

                    st.session_state.report_question = question

                st.success("분석이 완료되었습니다.")

            except Exception as e:

                st.error(
                    f"분석 오류: {str(e)}"
                )

    # 분석 결과 표시

    if st.session_state.report:

        st.divider()

        st.subheader("📊 분석 결과")

        st.markdown(
            st.session_state.report
        )

        st.download_button(
            label="📥 분석 보고서 다운로드",
            data=st.session_state.report,
            file_name="strategic_mind_report.md",
            mime="text/markdown",
            use_container_width=True,
        )


# ==========================================
# 5. 의사결정 기록 관리
# ==========================================

elif page == "의사결정 기록 관리":

    st.title("📚 의사결정 기록 관리")

    st.write(
        "저장된 과거 분석을 검색하고 수정하거나 삭제합니다."
    )

    st.divider()

    records = get_recent_decisions(500)

    if records:

        st.subheader("저장된 기록")

        search = st.text_input(
            "🔎 기록 검색",
            placeholder="사업, 파트너, 시장 등의 검색어",
        )

        # 검색 필터링

        filtered_records = [
            r for r in records
            if search.lower() in str(r[2]).lower()
            or search.lower() in str(r[3]).lower()
        ]

        st.caption(
            f"전체 {len(records)}건 / 검색 결과 "
            f"{len(filtered_records)}건"
        )

        if filtered_records:

            record_options = {
                f"#{r[0]} | {str(r[2])[:70]}": r[0]
                for r in filtered_records
            }

            selected_label = st.selectbox(
                "관리할 기록 선택",
                list(record_options.keys()),
            )

            record_id = record_options[selected_label]

            record = get_decision(record_id)

            if record:

                st.divider()

                st.subheader(
                    f"기록 상세 정보 #{record[0]}"
                )

                st.caption(
                    f"작성일: {record[1]}"
                )

                # 수정 영역

                st.markdown("### ✏️ 기록 수정")

                with st.form(
                    key=f"edit_form_{record_id}"
                ):

                    question_edit = st.text_area(
                        "분석 질문",
                        value=record[2] or "",
                        height=120,
                    )

                    analysis_edit = st.text_area(
                        "분석 결과",
                        value=record[3] or "",
                        height=350,
                    )

                    decision_edit = st.text_input(
                        "최종 판단",
                        value=record[4] or "",
                    )

                    submitted = st.form_submit_button(
                        "💾 변경 내용 저장",
                        use_container_width=True,
                    )

                    if submitted:

                        if not question_edit.strip():

                            st.warning(
                                "분석 질문을 입력하세요."
                            )

                        else:

                            update_decision(
                                record_id,
                                question_edit,
                                analysis_edit,
                                decision_edit,
                            )

                            st.success(
                                "기록이 수정되었습니다."
                            )

                            st.rerun()

                st.divider()

                # 삭제 영역

                st.markdown("### 🗑️ 기록 삭제")

                st.warning(
                    "삭제한 기록은 복구할 수 없습니다. "
                    "필요하다면 먼저 데이터베이스를 백업하세요."
                )

                confirm_delete = st.checkbox(
                    f"기록 #{record_id}을 영구 삭제하겠습니다.",
                    key=f"delete_confirm_{record_id}",
                )

                if st.button(
                    "선택한 기록 삭제",
                    type="secondary",
                    disabled=not confirm_delete,
                    use_container_width=True,
                ):

                    delete_decision(record_id)

                    st.success(
                        "선택한 기록을 삭제했습니다."
                    )

                    st.rerun()

        else:

            st.info(
                "검색 조건에 맞는 기록이 없습니다."
            )

    else:

        st.info(
            "아직 저장된 의사결정 기록이 없습니다."
        )


# ==========================================
# 6. 시스템 정보
# ==========================================

elif page == "시스템 정보":

    st.title("⚙️ STRATEGIC MIND 시스템 정보")

    st.subheader("전문 분석 모듈")

    modules = {
        "PEOPLE": "사람, 파트너, 조직 분석",
        "MARKET": "시장, 경쟁, 산업 구조 분석",
        "BUSINESS": "사업 모델, 재무 분석",
        "RISK": "위험, 실패 가능성 분석",
        "FUTURE": "미래 변화, 전략 분석",
        "DECISION": "통합 의사결정 분석",
    }

    for name, description in modules.items():

        with st.expander(name):

            st.write(description)

    st.divider()

    st.subheader("시스템 구성")

    st.markdown("""
    - Frontend: Streamlit
    - AI Engine: OpenAI Agents SDK
    - Model API: 사용자 지정 BASE_URL
    - Database: SQLite
    - Knowledge Base: Markdown
    """)

    st.info(
        "현재 버전은 기본 분석과 기록 관리를 위한 초기 개발 버전입니다."
    )


# ==========================================
# END
# ==========================================
