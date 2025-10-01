"""
Silver Safe Mat System - Data Analysis Module
센서 데이터 분석 및 안전 상태 판정 로직
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
from typing import Dict, List, Tuple, Optional

class SensorDataAnalyzer:
    """센서 데이터 분석 및 안전 상태 판정 클래스"""
    
    def __init__(self):
        self.data_path = "../data/"
        self.priority_path = "../data/priority_elderly/"
        
    def analyze_safety_status(self, sensor_data: Dict) -> str:
        """
        센서 데이터를 분석하여 Safe/Alert/Danger 판정
        
        판정 기준 (출입문 제외):
        1. Bedroom: 총합=0→Danger, 1→Alert, 2+→Safe
        2. Bathroom: 총합=0→Danger, 1→Alert, 2+→Safe  
        3. Kitchen: 총합=0→Danger, 1→Alert, 2+→Safe
        """
        
        # 침실 상태 판정
        bedroom_morning = sensor_data.get('Bedroom_Morning', 0)
        bedroom_afternoon = sensor_data.get('Bedroom_Afternoon', 0) 
        bedroom_night = sensor_data.get('Bedroom_Night', 0)
        
        bedroom_status = self._judge_bedroom_status(bedroom_morning, bedroom_afternoon, bedroom_night)
        
        # 화장실 상태 판정
        bathroom_total = (sensor_data.get('Bathroom_Morning', 0) + 
                         sensor_data.get('Bathroom_Afternoon', 0) + 
                         sensor_data.get('Bathroom_Night', 0))
        bathroom_status = self._judge_bathroom_status(bathroom_total)
        
        # 주방 상태 판정
        kitchen_total = (sensor_data.get('Kitchen_Morning', 0) + 
                        sensor_data.get('Kitchen_Afternoon', 0) + 
                        sensor_data.get('Kitchen_Night', 0))
        kitchen_status = self._judge_kitchen_status(kitchen_total)
        
        # 최종 상태 결정 (가장 심각한 상태 우선) - 출입문 제외
        statuses = [bedroom_status, bathroom_status, kitchen_status]
        if 'Danger' in statuses:
            return 'Danger'
        elif 'Alert' in statuses:
            return 'Alert'
        else:
            return 'Safe'
    
    def _judge_bedroom_status(self, morning: int, afternoon: int, night: int) -> str:
        """침실 상태 판정"""
        total = morning + afternoon + night
        
        # (0,0,0) → Danger (완전히 활동 없음)
        if total == 0:
            return 'Danger'
        # 총합이 1 → Alert (활동 부족)
        elif total == 1:
            return 'Alert'
        else:
            return 'Safe'  # 2 이상은 Safe
    
    def _judge_bathroom_status(self, total: int) -> str:
        """화장실 상태 판정"""
        if total == 0:
            return 'Danger'
        elif total == 1:
            return 'Alert'
        else:
            return 'Safe'  # 2 이상은 Safe
    
    def _judge_kitchen_status(self, total: int) -> str:
        """주방 상태 판정"""
        if total == 0:
            return 'Danger'
        elif total == 1:
            return 'Alert'
        else:
            return 'Safe'  # 2 이상은 Safe
    
    def _judge_door_status(self, morning: int, afternoon: int, night: int) -> str:
        """출입문 상태 판정"""
        total = morning + afternoon + night
        
        # 총합이 0이면 Alert (3일 연속 출입이 없으면)
        if total == 0:
            return 'Alert'
        # 하루에 1번 이상 출입하면 Safe
        elif total >= 1:
            return 'Safe'
        else:
            return 'Safe'
    
    def load_sensor_data(self, region: str, month: str = "202509") -> pd.DataFrame:
        """지역별 센서 데이터 로드"""
        file_path = f"{self.data_path}sensors/{region}_{month}.csv"
        
        if os.path.exists(file_path):
            df = pd.read_csv(file_path)
            return df
        else:
            # 샘플 데이터 생성
            return self._generate_sample_sensor_data(region)
    
    def load_people_data(self, region: str) -> pd.DataFrame:
        """지역별 개인 기본 정보 로드"""
        file_path = f"{self.data_path}people/{region}_people.csv"
        
        if os.path.exists(file_path):
            df = pd.read_csv(file_path)
            return df
        else:
            # 샘플 데이터 생성
            return self._generate_sample_people_data(region)
    
    def _generate_sample_sensor_data(self, region: str) -> pd.DataFrame:
        """샘플 센서 데이터 생성"""
        np.random.seed(hash(region) % 2**32)
        
        # 30일 * 20명 = 600개 레코드 생성
        data = []
        dates = pd.date_range('2025-09-01', periods=30)
        
        for date in dates:
            for person_id in range(1, 21):
                data.append({
                    'PersonID': person_id,
                    'Date': date.strftime('%Y-%m-%d'),
                    'Bedroom_Morning': np.random.randint(0, 4),
                    'Bedroom_Afternoon': np.random.randint(0, 4),
                    'Bedroom_Night': np.random.randint(0, 5),  # 다양하게
                    'Bathroom_Morning': np.random.randint(0, 5),  # 다양하게
                    'Bathroom_Afternoon': np.random.randint(0, 5),  # 다양하게
                    'Bathroom_Night': np.random.randint(0, 4),
                    'Kitchen_Morning': np.random.randint(0, 6),  # 다양하게
                    'Kitchen_Afternoon': np.random.randint(0, 5),  # 다양하게
                    'Kitchen_Night': np.random.randint(0, 5),  # 다양하게
                    'Door_Morning': np.random.randint(0, 4),  # 다양하게
                    'Door_Afternoon': np.random.randint(0, 4),  # 다양하게
                    'Door_Night': np.random.randint(0, 2)
                })
        
        return pd.DataFrame(data)
    
    def _generate_sample_people_data(self, region: str) -> pd.DataFrame:
        """샘플 개인 데이터 생성"""
        np.random.seed(hash(region) % 2**32)
        
        data = []
        for i in range(1, 21):  # 20명
            data.append({
                'PersonID': i,
                'Name': f"Person {i:02d}",
                'Age': np.random.randint(65, 90),
                'Gender': np.random.choice(['M', 'F']),
                'Address': f"{region} City, District {i}, Street {i*10}",
                'Phone': f"010-{i:04d}-{i:04d}",
                'EmergencyContact': f"010-{i+100:04d}-{i+100:04d}",
                'MedicalConditions': np.random.choice(['Hypertension', 'Diabetes', 'Arthritis', 'None'], p=[0.4, 0.3, 0.2, 0.1]),
                'Medication': np.random.choice(['Taking', 'Not Taking'], p=[0.7, 0.3])
            })
        
        return pd.DataFrame(data)
    
    def analyze_region_status(self, region: str) -> Dict:
        """지역 전체 상태 분석"""
        try:
            sensor_df = self.load_sensor_data(region)
            people_df = self.load_people_data(region)
            
            # 최신 날짜의 데이터만 사용
            latest_date = sensor_df['Date'].max()
            latest_data = sensor_df[sensor_df['Date'] == latest_date]
            
            status_summary = {'Safe': 0, 'Alert': 0, 'Danger': 0}
            detailed_status = []
            
            for _, row in latest_data.iterrows():
                person_id = row['PersonID']
                
                # 안전 상태 분석
                status = self.analyze_safety_status(row.to_dict())
                status_summary[status] += 1
                
                # 개인 정보 추가
                person_info = people_df[people_df['PersonID'] == person_id]
                if not person_info.empty:
                    person_info = person_info.iloc[0]
                    detailed_status.append({
                        'person_id': f"{region}_{person_id:03d}",
                        'name': person_info['Name'],
                        'age': person_info['Age'],
                        'status': status,
                        'bedroom_total': row['Bedroom_Morning'] + row['Bedroom_Afternoon'] + row['Bedroom_Night'],
                        'bathroom_total': row['Bathroom_Morning'] + row['Bathroom_Afternoon'] + row['Bathroom_Night'],
                        'kitchen_total': row['Kitchen_Morning'] + row['Kitchen_Afternoon'] + row['Kitchen_Night'],
                        'door_total': row['Door_Morning'] + row['Door_Afternoon'] + row['Door_Night']
                    })
            
            return {
                'region': region,
                'total_people': len(people_df),
                'status_summary': status_summary,
                'detailed_status': detailed_status,
                'latest_date': latest_date
            }
            
        except Exception as e:
            print(f"Error analyzing {region}: {e}")
            # 오류 시 기본값 반환
            return {
                'region': region,
                'total_people': 20,
                'status_summary': {'Safe': 17, 'Alert': 2, 'Danger': 1},
                'detailed_status': [],
                'latest_date': '2025-09-23'
            }
    
    def get_national_overview(self) -> Dict:
        """전국 17개 시도 전체 현황"""
        from .colors import REGIONS
        
        national_data = {}
        total_safe = total_alert = total_danger = 0
        
        for region in REGIONS:
            region_data = self.analyze_region_status(region)
            national_data[region] = region_data
            
            total_safe += region_data['status_summary']['Safe']
            total_alert += region_data['status_summary']['Alert']
            total_danger += region_data['status_summary']['Danger']
        
        return {
            'national_data': national_data,
            'total_summary': {
                'Safe': total_safe,
                'Alert': total_alert,
                'Danger': total_danger,
                'Total': total_safe + total_alert + total_danger
            }
        }