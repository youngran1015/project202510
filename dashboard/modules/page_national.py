"""
Silver Safe Mat System - National Overview Page
streamlit.components를 사용한 대한민국 지도 구현
"""

import streamlit as st
import streamlit.components.v1 as components
import folium
import pandas as pd
from .colors import COLORS, REGIONS, REGION_NAMES_EN, STATUS_COLORS, STATUS_EMOJIS
from .data_analyzer import SensorDataAnalyzer

def show_national_overview():
    """국가 개요 페이지 표시"""
    
    st.title("🗺️ National Overview")
    st.markdown("### IoT Monitoring Dashboard for Elderly Living Alone (65+)")
    
    # 데이터 분석기 가져오기
    analyzer = st.session_state.get('analyzer', SensorDataAnalyzer())
    
    # 전체 데이터 로드 및 분석
    with st.spinner("Loading national data..."):
        national_data = analyzer.get_national_overview()
    
    # 전체 요약 통계
    total_summary = national_data['total_summary']
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="🟢 Safe",
            value=total_summary['Safe'],
            delta=f"{total_summary['Safe']/total_summary['Total']*100:.1f}%"
        )
    
    with col2:
        st.metric(
            label="🟡 Alert", 
            value=total_summary['Alert'],
            delta=f"{total_summary['Alert']/total_summary['Total']*100:.1f}%"
        )
    
    with col3:
        st.metric(
            label="🔴 Danger",
            value=total_summary['Danger'],
            delta=f"{total_summary['Danger']/total_summary['Total']*100:.1f}%"
        )
    
    with col4:
        st.metric(
            label="👥 Total",
            value=total_summary['Total'],
            delta="17 Regions"
        )
    
    st.markdown("---")
    
    # 대한민국 지도 생성
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### 📍 South Korea Regional Status Map")
        
        # 대한민국 중심 좌표
        m = folium.Map(
            location=[36.5, 127.5],
            zoom_start=7,
            tiles='OpenStreetMap'
        )
        
        # 각 지역별 마커 추가
        region_coordinates = get_region_coordinates()
        
        for region in REGIONS:
            if region in national_data['national_data']:
                region_data = national_data['national_data'][region]
                status_summary = region_data['status_summary']
                
                # 상태에 따른 색상 결정
                if status_summary['Danger'] > 0:
                    color = 'red'
                    region_status = 'Danger'
                elif status_summary['Alert'] > 0:
                    color = 'orange'
                    region_status = 'Alert'
                else:
                    color = 'green'
                    region_status = 'Safe'
                
                # 좌표 가져오기
                if region in region_coordinates:
                    lat, lon = region_coordinates[region]
                    
                    # 픽토그래프 생성
                    pictograph = create_pictograph(region_data)
                    
                    # 팝업 내용
                    popup_content = f"""
                    <div style="width: 300px; font-family: Arial, sans-serif;">
                        <h3 style="margin: 0; color: #1E293B;">{REGION_NAMES_EN[region]}</h3>
                        <p style="margin: 5px 0;"><strong>Overall Status:</strong> {STATUS_EMOJIS[region_status]} {region_status}</p>
                        <p style="margin: 5px 0;"><strong>Total Elderly:</strong> {region_data['total_people']}</p>
                        <hr style="margin: 10px 0;">
                        <div style="background-color: #FFFBEB; padding: 10px; border-radius: 5px;">
                            {pictograph}
                        </div>
                        <hr style="margin: 10px 0;">
                        <p style="margin: 5px 0; font-size: 12px; color: #666;">
                            <strong>Last Updated:</strong> {region_data['latest_date']}
                        </p>
                        <p style="margin: 5px 0; font-size: 12px; color: #FF6B1A;">
                            📊 Click to view detailed regional analysis
                        </p>
                    </div>
                    """
                    
                    # 마커 추가
                    folium.Marker(
                        [lat, lon],
                        popup=folium.Popup(popup_content, max_width=350),
                        tooltip=f"{REGION_NAMES_EN[region]} - {region_status}",
                        icon=folium.Icon(
                            color=color, 
                            icon='home'
                        )
                    ).add_to(m)
        
        # streamlit components를 사용해 지도 표시
        map_html = m._repr_html_()
        components.html(map_html, height=600)
    
    with col2:
        st.markdown("### 📊 Regional Summary")
        
        # 지역별 요약 테이블
        summary_data = []
        for region in REGIONS:
            if region in national_data['national_data']:
                region_data = national_data['national_data'][region]
                status_summary = region_data['status_summary']
                
                # 상태 결정
                if status_summary['Danger'] > 0:
                    region_status = 'Danger'
                elif status_summary['Alert'] > 0:
                    region_status = 'Alert'
                else:
                    region_status = 'Safe'
                
                summary_data.append({
                    'Region': REGION_NAMES_EN[region][:15] + '...' if len(REGION_NAMES_EN[region]) > 15 else REGION_NAMES_EN[region],
                    'Total': region_data['total_people'],
                    'Safe': status_summary['Safe'],
                    'Alert': status_summary['Alert'],
                    'Danger': status_summary['Danger'],
                    'Status': f"{STATUS_EMOJIS[region_status]} {region_status}"
                })
        
        summary_df = pd.DataFrame(summary_data)
        
        # 테이블 표시
        st.dataframe(
            summary_df,
            use_container_width=True,
            hide_index=True
        )
    
    st.markdown("---")
    
    # 위험 지역 경고
    danger_regions = []
    alert_regions = []
    
    for region in REGIONS:
        if region in national_data['national_data']:
            region_data = national_data['national_data'][region]
            if region_data['status_summary']['Danger'] > 0:
                danger_regions.append(REGION_NAMES_EN[region])
            elif region_data['status_summary']['Alert'] > 0:
                alert_regions.append(REGION_NAMES_EN[region])
    
    if danger_regions:
        st.error(f"🚨 **Critical Alert**: {len(danger_regions)} region(s) have individuals in critical condition requiring immediate attention.")
        st.error(f"**Affected regions:** {', '.join(danger_regions[:3])}{'...' if len(danger_regions) > 3 else ''}")
    
    if alert_regions:
        st.warning(f"⚠️ **Monitoring Required**: {len(alert_regions)} region(s) have individuals requiring increased monitoring.")
    
    if not danger_regions and not alert_regions:
        st.success("✅ **All Clear**: No critical situations detected across all regions. System operating normally.")

def create_pictograph(region_data):
    """지역별 픽토그래프 생성"""
    status_summary = region_data['status_summary']
    
    safe_count = status_summary['Safe']
    alert_count = status_summary['Alert']
    danger_count = status_summary['Danger']
    
    # HTML 기반 픽토그래프
    pictograph = f"""
    <div style="text-align: left; line-height: 1.6;">
        <p style="margin: 5px 0; color: #28A745;"><strong>🟢 Safe:</strong> {safe_count} people</p>
        <p style="margin: 5px 0; color: #FACC15;"><strong>🟡 Alert:</strong> {alert_count} people</p>
        <p style="margin: 5px 0; color: #D94A45;"><strong>🔴 Danger:</strong> {danger_count} people</p>
    </div>
    """
    
    return pictograph

def get_region_coordinates():
    """지역별 좌표 반환 (대한민국 지도)"""
    return {
        'Seoul': (37.5665, 126.9780),      # 서울
        'Busan': (35.1796, 129.0756),      # 부산
        'Daegu': (35.8714, 128.6014),      # 대구
        'Incheon': (37.4563, 126.7052),    # 인천
        'Gwangju': (35.1595, 126.8526),    # 광주
        'Daejeon': (36.3504, 127.3845),    # 대전
        'Ulsan': (35.5384, 129.3114),      # 울산
        'Sejong': (36.4800, 127.2890),     # 세종
        'Gyeonggi': (37.4138, 127.5183),   # 경기도
        'Gangwon': (37.8228, 128.1555),    # 강원도
        'Chungbuk': (36.8065, 127.1522),   # 충청북도
        'Chungnam': (36.5184, 126.8000),   # 충청남도
        'Jeonbuk': (35.7175, 127.1530),    # 전라북도
        'Jeonnam': (34.8679, 126.9910),    # 전라남도
        'Gyeongbuk': (36.4919, 128.8889),  # 경상북도
        'Gyeongnam': (35.4606, 128.2132),  # 경상남도
        'Jeju': (33.4996, 126.5312)        # 제주도
    }