"""
Silver Safe Mat Network System - Main Application
IoT Monitoring Dashboard for Elderly Living Alone (65+)
Streamlit Cloud Compatible Version
"""

import streamlit as st
import sys
import os

# Add the dashboard directory to the Python path for Streamlit Cloud
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dashboard'))

# Page configuration
st.set_page_config(
    page_title="Silver Safe Mat Network System",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    """Main application function"""
    
    # Import modules (after setting up the path)
    try:
        from modules.colors import COLORS, REGIONS, REGION_NAMES_EN
        from modules.data_analyzer import SensorDataAnalyzer
        from modules.page_national import show_national_overview
        # TODO: 나중에 추가할 모듈들
        # from modules.page_regional import show_regional_details  
        # from modules.page_individual import show_individual_monitor
        # from modules.page_priority import show_priority_elderly
        # from modules.page_sensor import show_sensor_management
    except ImportError as e:
        st.error(f"Module import error: {e}")
        st.error("Please ensure all required modules are in the modules/ directory")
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
        <p style="color: {COLORS['sidebar_text']}; margin: 5px 0 0 0; font-size: 14px;">IoT Monitoring System</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Navigation menu (임시로 1개만)
    menu_items = [
        "🗺️ National Overview"
        # TODO: 모듈 완성되면 추가
        # "📊 Regional Details", 
        # "👤 Individual Monitor",
        # "🚨 Priority Elderly",
        # "⚙️ Sensor Management"
    ]
    
    st.sidebar.markdown("### 📋 Navigation")
    selected_menu = st.sidebar.selectbox(
        "Select Page",
        menu_items,
        key="main_navigation"
    )
    
    # Initialize data analyzer in session state
    if 'analyzer' not in st.session_state:
        st.session_state.analyzer = SensorDataAnalyzer()
    
    # Page routing (임시로 1개만)
    if selected_menu == "🗺️ National Overview":
        show_national_overview()
    # TODO: 모듈 완성되면 주석 해제
    # elif selected_menu == "📊 Regional Details":
    #     show_regional_details()
    # elif selected_menu == "👤 Individual Monitor":
    #     show_individual_monitor()
    # elif selected_menu == "🚨 Priority Elderly":
    #     show_priority_elderly()
    # elif selected_menu == "⚙️ Sensor Management":
    #     show_sensor_management()
    
    # Sidebar footer
    st.sidebar.markdown("---")
    st.sidebar.markdown("""
    <div style="text-align: center; color: #9CA3AF; font-size: 12px;">
        <p>Silver Safe Mat Network System</p>
        <p>IoT Monitoring Dashboard for Elderly</p>
        <p style="margin-top: 10px;">© 2025 All Rights Reserved</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
