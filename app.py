"""
Silver Safe Mat Network System - Main Application
IoT Monitoring Dashboard for Elderly Living Alone (65+)
Streamlit Cloud Compatible Version - 기존 코드 통합
"""

import streamlit as st
import sys
import os

# streamlit_app.py의 디렉토리 이동 로직 적용
current_dir = os.path.dirname(os.path.abspath(__file__))
dashboard_dir = os.path.join(current_dir, 'dashboard')

# dashboard 디렉토리 존재 확인
if not os.path.exists(dashboard_dir):
    st.error("❌ Error: dashboard directory not found!")
    st.stop()

# dashboard 디렉토리로 작업 디렉토리 변경
os.chdir(dashboard_dir)

# Python path에 modules 추가
sys.path.insert(0, os.getcwd())

# Page configuration
st.set_page_config(
    page_title="Silver Safe Mat Network System",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    """Main application function"""
    
    # Import colors (필수 모듈)
    try:
        from modules.colors import COLORS
    except ImportError as e:
        st.error(f"Critical error: colors module not found - {e}")
        st.stop()
    
    # Custom CSS styling
    st.markdown(f"""
    <style>
        .main .block-container {{
            background-color: {COLORS['bg_odd']};
            padding-top: 2rem;
            padding-bottom: 2rem;
        }}
        
        .sidebar .sidebar-content {{
            background-color: {COLORS['sidebar']};
        }}
        
        h1, h2, h3 {{
            color: {COLORS['text_main']};
        }}
        
        .metric-card {{
            background: linear-gradient(135deg, {COLORS['bg_odd']} 0%, {COLORS['bg_even']} 100%);
            padding: 20px;
            border-radius: 12px;
            border-left: 4px solid {COLORS['accent']};
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            margin: 10px 0;
        }}
        
        .status-safe {{
            background-color: #D4EDDA;
            color: #155724;
            padding: 4px 12px;
            border-radius: 20px;
            font-weight: bold;
            font-size: 12px;
        }}
        
        .status-alert {{
            background-color: #FFF3CD;
            color: #856404;
            padding: 4px 12px;
            border-radius: 20px;
            font-weight: bold;
            font-size: 12px;
        }}
        
        .status-danger {{
            background-color: #F8D7DA;
            color: #721C24;
            padding: 4px 12px;
            border-radius: 20px;
            font-weight: bold;
            font-size: 12px;
        }}
    </style>
    """, unsafe_allow_html=True)
    
    # Sidebar header
    st.sidebar.markdown(f"""
    <div style="text-align: center; padding: 20px 0; border-bottom: 2px solid {COLORS['accent']};">
        <h1 style="color: {COLORS['accent']}; margin: 0; font-size: 24px;">🏠 Silver Safe Mat Network</h1>
        <p style="color: #FFFFFF; margin: 5px 0 0 0; font-size: 14px;">IoT Monitoring System</p>
    </div>
    """, unsafe_allow_html=True)
    
    # 기본 페이지 설정
    if 'current_page' not in st.session_state:
        st.session_state.current_page = "national"
    
    # Navigation menu (독립적인 버튼들)
    st.sidebar.markdown("### 📋 Navigation")
    
    # 각 페이지 모듈 가용성 체크
    available_pages = {
        "national": False,
        "regional": False,
        "individual": False,
        "priority": False,
        "sensor": False
    }
    
    # National Overview 체크
    try:
        from modules.page_national import show_national_overview
        available_pages["national"] = True
    except ImportError:
        pass
    
    # Regional Details 체크
    try:
        from modules.page_regional import render_regional_page
        available_pages["regional"] = True
    except ImportError:
        pass
    
    # Priority Elderly 체크
    try:
        from modules.page_priority import render_priority_page
        available_pages["priority"] = True
    except ImportError:
        pass
    
    # Individual Monitor 체크
    try:
        from modules.page_individual import render_individual_page
        available_pages["individual"] = True
    except ImportError:
        pass
    
    # Sensor Management 체크
    try:
        from modules.page_sensor import render_sensor_page
        available_pages["sensor"] = True
    except ImportError:
        pass
    
    # 버튼으로 페이지 선택 (가용한 것만 활성화)
    if available_pages["national"]:
        if st.sidebar.button("🗺️ National Overview", use_container_width=True):
            st.session_state.current_page = "national"
    else:
        st.sidebar.button("🗺️ National Overview (Unavailable)", use_container_width=True, disabled=True)
    
    if available_pages["regional"]:
        if st.sidebar.button("📊 Regional Details", use_container_width=True):
            st.session_state.current_page = "regional"
    else:
        st.sidebar.button("📊 Regional Details (Unavailable)", use_container_width=True, disabled=True)
    
    if available_pages["priority"]:
        if st.sidebar.button("🚨 Priority Elderly", use_container_width=True):
            st.session_state.current_page = "priority"
    else:
        st.sidebar.button("🚨 Priority Elderly (Unavailable)", use_container_width=True, disabled=True)
    
    if available_pages["individual"]:
        if st.sidebar.button("👤 Individual Monitor", use_container_width=True):
            st.session_state.current_page = "individual"
    else:
        st.sidebar.button("👤 Individual Monitor (Coming Soon)", use_container_width=True, disabled=True)
    
    # Sensor Management 버튼
    if available_pages["sensor"]:
        if st.sidebar.button("⚙️ Sensor Management", use_container_width=True):
            st.session_state.current_page = "sensor"
    else:
        st.sidebar.button("⚙️ Sensor Management (Coming Soon)", use_container_width=True, disabled=True)
    
    # Page routing with error handling
    try:
        if st.session_state.current_page == "national" and available_pages["national"]:
            from modules.page_national import show_national_overview
            show_national_overview()
        
        elif st.session_state.current_page == "regional" and available_pages["regional"]:
            from modules.page_regional import render_regional_page
            render_regional_page()
        
        elif st.session_state.current_page == "priority" and available_pages["priority"]:
            from modules.page_priority import render_priority_page
            render_priority_page()
        
        elif st.session_state.current_page == "individual" and available_pages["individual"]:
            from modules.page_individual import render_individual_page
            render_individual_page()
        
        # Sensor Management 페이지
        elif st.session_state.current_page == "sensor" and available_pages["sensor"]:
            from modules.page_sensor import render_sensor_page
            render_sensor_page()
        
        else:
            st.error("⚠️ Selected page is not available")
            st.info("Please select another page from the sidebar")
    
    except Exception as e:
        st.error(f"❌ Error loading page: {str(e)}")
        st.info("This page encountered an error but other pages should work normally")
        
        # 에러 상세 정보 (디버깅용)
        with st.expander("🔍 Error Details (for debugging)"):
            st.code(str(e))
            import traceback
            st.code(traceback.format_exc())
    
    # Sidebar footer
    st.sidebar.markdown("---")
    st.sidebar.markdown(f"""
    <div style="text-align: center; color: #9CA3AF; font-size: 12px;">
        <p>Silver Safe Mat Network System</p>
        <p>IoT Monitoring Dashboard for Elderly</p>
        <p style="margin-top: 10px;">© 2025 All Rights Reserved</p>
        <p style="margin-top: 10px; color: {'#28A745' if sum(available_pages.values()) >= 3 else '#FFC107'};">
            ✓ {sum(available_pages.values())}/5 modules loaded
        </p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()