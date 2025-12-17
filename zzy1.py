#!/usr/bin/env python
# coding: utf-8

# In[2]:


import streamlit as st
import joblib
import pandas as pd
import os

# 页面配置
st.set_page_config(page_title="制造业职业紧张评估", layout="centered")

# 自定义样式
st.markdown(
    """
    <div style='text-align: center; margin-bottom: 10px;'>
        <h3 style='color: #2E4057; font-weight: bold;'>制造业员工职业紧张风险快速筛查评估系统</h3>
    </div>
    <div style='text-align: left; margin-bottom: 30px;'>
        <p style='color: #666; font-size: 14px; text-indent: 2em;'>系统通过收集工作时长、疲劳积蓄程度等信息，筛查潜在的职业紧张风险，是初步筛查工具而非正式医学诊断。填写便捷，结果可为调整工作生活节奏提供参考！</p >
    </div>
    <p style='font-size: 18px; font-weight: bold;'>请输入员工信息</p >
    """,
    unsafe_allow_html=True
)

# 加载制造业模型
model_path = "manu_occupation_stress_model.pkl"
if not os.path.exists(model_path):
    st.error("制造业模型文件不存在，请先运行train_manufacturing_model.py生成！")
    st.stop()
model = joblib.load(model_path)

# -------------------------- 制造业特征输入组件 --------------------------
# 1. 年龄
age_options = ['20-25', '26-35', '36-60']
age = st.radio("年龄", age_options, horizontal=False, index=2)  # 默认选中36-60
age = age_options.index(age) + 1

# 2. 教育程度
edu_options = ["初中及以下", "高中或中专", "大专或高职", "大学本科", "研究生及以上"]
edu = st.radio("教育程度", edu_options, horizontal=False, index=0)  # 默认选中初中及以下
edu = edu_options.index(edu) + 1

# 3. 收入水平
income_options = ["少于3000元", "3000-4999元", "5000-6999元", "7000-8999元", "9000-10999元", "11000元及以上"]
income = st.radio("收入水平", income_options, horizontal=False, index=2)  # 默认选中5000-6999元
income = income_options.index(income) + 1

# 4. 工龄
work_age_options = ['1-10', '11-20', '≥21']
work_age = st.radio("工龄（年）", work_age_options, horizontal=False, index=2)  # 默认选中≥21
work_age = work_age_options.index(work_age) + 1

# 5. 当前岗位工龄
post_age_options = ['1-5', '6-10', '≥11']
post_age = st.radio("当前岗位工龄（年）", post_age_options, horizontal=False, index=0)  # 默认选中1-5
post_age = post_age_options.index(post_age) + 1

# 6. 周均工作时间
weekly_hours_options = ['35-40', '41-48', '49-54', '≥55']
weekly_hours = st.radio("周均工作时间（小时）", weekly_hours_options, horizontal=False, index=3)  # 默认选中≥55
weekly_hours = weekly_hours_options.index(weekly_hours) + 1

# 7. 日均加班时间
daily_overtime = st.number_input("日均加班时间（小时）", value=0, min_value=0, max_value=10)

# 8. 低强度锻炼
low_exercise_options = ["无", "偶尔，1-3次/月", "有，1-3次/周", "经常，4-6次/周", "每天"]
low_exercise = st.radio("低强度锻炼（外出时是否有步行/骑行≥30分钟）", low_exercise_options, horizontal=False, index=1)  # 默认选中偶尔
low_exercise = low_exercise_options.index(low_exercise) + 1

# 9. 睡眠状况（改为1~10分评分，映射到0/1）
st.markdown("<p style='font-size: 16px; margin-top: 15px;'>睡眠状况（1~10分，1=最差，10=最好）：</p>", unsafe_allow_html=True)
sleep_score = st.slider(
    "睡眠状况评分",
    min_value=1,
    max_value=10,
    value=6,  # 默认6分（对应较好）
    label_visibility="collapsed"
)
# 映射规则：1~5分→0（较差），6~10分→1（较好）
sleep_status = 1 if 6 <= sleep_score <= 10 else 0

# 10. 生活满意度（改为1~10分滑动评分，无需映射，直接使用评分值）
st.markdown("<p style='font-size: 16px; margin-top: 15px;'>生活满意度（1~10分，1=最低，10=最高）：</p>", unsafe_allow_html=True)
life_satisfaction = st.slider(
    "生活满意度评分",
    min_value=1,
    max_value=10,
    value=5,  # 默认5分（可根据需求调整）
    label_visibility="collapsed"
)
# 无需映射，直接将评分值作为特征（1→1，10→10）

# 11. 疲劳积蓄程度（改为1~10分评分，映射到0~7）
st.markdown("<p style='font-size: 16px; margin-top: 15px;'>疲劳积蓄程度（1~10分，1=最低，10=最高）：</p>", unsafe_allow_html=True)
fatigue_score = st.slider(
    "疲劳积蓄程度评分",
    min_value=1,
    max_value=10,
    value=8,  # 默认8分（对应7）
    label_visibility="collapsed"
)
# 映射规则：1→0、2→1、3→2、4→3、5→4、6→5、7→6、8-10→7（对应原表疲劳程度得分的0~7）
if fatigue_score == 1:
    fatigue_degree = 0
elif fatigue_score == 2:
    fatigue_degree = 1
elif fatigue_score == 3:
    fatigue_degree = 2
elif fatigue_score == 4:
    fatigue_degree = 3
elif fatigue_score == 5:
    fatigue_degree = 4
elif fatigue_score == 6:
    fatigue_degree = 5
elif fatigue_score == 7:
    fatigue_degree = 6
else:  # 8-10分
    fatigue_degree = 7

# -------------------------- 预测与结果展示 --------------------------
input_data = pd.DataFrame({
    '年龄': [age],
    '教育程度': [edu],
    '收入水平': [income],
    '工龄': [work_age],
    '当前岗位工龄': [post_age],
    '周均工作时间': [weekly_hours],
    '日均加班时间': [daily_overtime],
    '低强度锻炼': [low_exercise],
    '睡眠状况': [sleep_status],
    '生活满意度': [life_satisfaction],
    '疲劳积蓄程度': [fatigue_degree]
})

if st.button("进行职业紧张风险评估"):
    prediction = model.predict(input_data)[0]
    prediction = int(prediction)
    st.subheader("评估结果")
    if prediction == 1:
        st.success(f"该员工的职业紧张程度等级为：{prediction}级")
    elif prediction == 2:
        st.info(f"该员工的职业紧张程度等级为：{prediction}级")
    elif prediction == 3:
        st.warning(f"该员工的职业紧张程度等级为：{prediction}级")
    elif prediction == 4:
        st.error(f"该员工的职业紧张程度等级为：{prediction}级")

# 模型评估（需在训练时保存准确率）
st.subheader("模型评估")
st.write("模型在测试集上的准确率：0.73")  # 替换为实际训练的准确率

# 等级说明
st.markdown(
    """
    <div style='margin-top: 20px; padding: 10px; background-color: #f0f2f6; border-radius: 5px;'>
        <p style='font-size: 14px; color: #333;'><strong>职业紧张程度等级说明：</strong></p>
        <p style='font-size: 13px; color: #666;'>1级：低紧张程度 | 2级：中低紧张程度 | 3级：中高紧张程度 | 4级：高紧张程度</p>
        <p style='font-size: 13px; color: #666; margin-top: 8px;'><strong>评分映射说明：</strong></p>
        <p style='font-size: 12px; color: #666;'>• 睡眠状况：1-5分→较差（0），6-10分→较好（1）</p>
        <p style='font-size: 12px; color: #666;'>• 生活满意度：1-10分直接对应原表生活满意度new的1-10分（无需映射）</p>
        <p style='font-size: 12px; color: #666;'>• 疲劳积蓄程度：1→0，2→1，3→2，4→3，5→4，6→5，7→6，8-10→7（对应原表疲劳程度得分）</p>
    </div>
    """,
    unsafe_allow_html=True
)


# In[ ]:




