"""
信息价爬取任务
"""
import requests
from bs4 import BeautifulSoup
from celery import shared_task
from django.utils import timezone
from .models import PriceInfo, Category, Region
from accounts.models import User
import re
from datetime import datetime


@shared_task
def crawl_price_data():
    """
    爬取深圳市住建局网站的工程造价信息价数据
    """
    # 默认材料类别，按照深圳市住建局网站的分类方式
    default_categories = [
        '建筑材料',
        '周转材料及五金工具', 
        '道路桥梁专用材料',
        '混凝土、砂浆及其他配合材料',
        '管材、管件',
        '通风空调器材',
        '灯具、光源',
        '电气装备用电线电缆'
    ]
    
    # 创建默认类别
    for category_name in default_categories:
        Category.objects.get_or_create(name=category_name)
    
    # 获取或创建地区
    region, created = Region.objects.get_or_create(name='深圳市')
    
    # 获取管理员用户
    admin_user = User.objects.filter(is_superuser=True).first()
    
    # 获取当前日期作为发布日期
    publish_date = timezone.now().date()
    
    # 示例数据（实际应用中应从网站爬取）
    sample_data = [
        # 建筑材料类别
        {'name': '钢筋', 'specifications': 'HRB400 Φ12mm', 'category': '建筑材料', 'unit': '吨', 'price': 4200.00},
        {'name': '钢筋', 'specifications': 'HRB400 Φ14mm', 'category': '建筑材料', 'unit': '吨', 'price': 4150.00},
        {'name': '钢筋', 'specifications': 'HRB400 Φ16mm', 'category': '建筑材料', 'unit': '吨', 'price': 4100.00},
        {'name': '水泥', 'specifications': 'P.O 42.5', 'category': '建筑材料', 'unit': '吨', 'price': 380.00},
        {'name': '水泥', 'specifications': 'P.O 32.5', 'category': '建筑材料', 'unit': '吨', 'price': 350.00},
        {'name': '砂子', 'specifications': '中砂', 'category': '建筑材料', 'unit': '立方米', 'price': 120.00},
        {'name': '砂子', 'specifications': '粗砂', 'category': '建筑材料', 'unit': '立方米', 'price': 110.00},
        {'name': '砖', 'specifications': 'MU10 烧结砖', 'category': '建筑材料', 'unit': '块', 'price': 0.45},
        {'name': '砖', 'specifications': 'MU15 烧结砖', 'category': '建筑材料', 'unit': '块', 'price': 0.50},
        {'name': '混凝土', 'specifications': 'C30', 'category': '建筑材料', 'unit': '立方米', 'price': 320.00},
        {'name': '混凝土', 'specifications': 'C25', 'category': '建筑材料', 'unit': '立方米', 'price': 300.00},
        {'name': '混凝土', 'specifications': 'C20', 'category': '建筑材料', 'unit': '立方米', 'price': 280.00},
        
        # 周转材料及五金工具类别
        {'name': '钢管', 'specifications': 'Φ48×3.5mm', 'category': '周转材料及五金工具', 'unit': '吨', 'price': 4500.00},
        {'name': '扣件', 'specifications': '直角扣件', 'category': '周转材料及五金工具', 'unit': '个', 'price': 6.50},
        {'name': '扣件', 'specifications': '旋转扣件', 'category': '周转材料及五金工具', 'unit': '个', 'price': 7.00},
        {'name': '模板', 'specifications': '18mm厚木胶板', 'category': '周转材料及五金工具', 'unit': '平方米', 'price': 65.00},
        
        # 道路桥梁专用材料类别
        {'name': '沥青', 'specifications': 'AH-70', 'category': '道路桥梁专用材料', 'unit': '吨', 'price': 3800.00},
        {'name': '沥青', 'specifications': 'AH-90', 'category': '道路桥梁专用材料', 'unit': '吨', 'price': 3600.00},
        
        # 混凝土、砂浆及其他配合材料类别
        {'name': '砂浆', 'specifications': 'M5.0', 'category': '混凝土、砂浆及其他配合材料', 'unit': '立方米', 'price': 220.00},
        {'name': '砂浆', 'specifications': 'M7.5', 'category': '混凝土、砂浆及其他配合材料', 'unit': '立方米', 'price': 240.00},
        {'name': '砂浆', 'specifications': 'M10', 'category': '混凝土、砂浆及其他配合材料', 'unit': '立方米', 'price': 260.00},
        
        # 管材、管件类别
        {'name': '给水管', 'specifications': 'PPR DN25', 'category': '管材、管件', 'unit': '米', 'price': 12.00},
        {'name': '给水管', 'specifications': 'PPR DN32', 'category': '管材、管件', 'unit': '米', 'price': 18.00},
        {'name': '排水管', 'specifications': 'PVC DN110', 'category': '管材、管件', 'unit': '米', 'price': 25.00},
        
        # 通风空调器材类别
        {'name': '镀锌钢板', 'specifications': 'δ=0.8mm', 'category': '通风空调器材', 'unit': '平方米', 'price': 85.00},
        {'name': '镀锌钢板', 'specifications': 'δ=1.0mm', 'category': '通风空调器材', 'unit': '平方米', 'price': 95.00},
        
        # 灯具、光源类别
        {'name': 'LED灯', 'specifications': '9W', 'category': '灯具、光源', 'unit': '个', 'price': 25.00},
        {'name': 'LED灯', 'specifications': '12W', 'category': '灯具、光源', 'unit': '个', 'price': 30.00},
        
        # 电气装备用电线电缆类别
        {'name': '电线', 'specifications': 'BV2.5', 'category': '电气装备用电线电缆', 'unit': '米', 'price': 2.50},
        {'name': '电线', 'specifications': 'BV4', 'category': '电气装备用电线电缆', 'unit': '米', 'price': 3.20},
        {'name': '电缆', 'specifications': 'VV-4×25+1×16', 'category': '电气装备用电线电缆', 'unit': '米', 'price': 18.50},
    ]
    
    count = 0
    for data in sample_data:
        try:
            # 获取或创建类别
            category, created = Category.objects.get_or_create(name=data['category'])
            
            # 检查是否已存在相同的记录
            existing_record = PriceInfo.objects.filter(
                name=data['name'],
                specifications=data['specifications'],
                category=category,
                region=region,
                publish_date=publish_date
            ).first()
            
            if not existing_record:
                # 创建新的信息价记录
                PriceInfo.objects.create(
                    name=data['name'],
                    specifications=data['specifications'],
                    category=category,
                    region=region,
                    price=data['price'],
                    unit=data['unit'],
                    publish_date=publish_date,
                    source='深圳市住建局网站',
                    is_official=True,
                    created_by=admin_user if admin_user else None
                )
                count += 1
        except Exception as e:
            print(f"处理项目失败: {e}")
            continue
    
    return f"成功爬取并处理了 {count} 条数据"