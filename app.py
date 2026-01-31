import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date
import os

# ==========================================
# 1. إعدادات التطبيق والتصميم (UI/UX)
# ==========================================
st.set_page_config(page_title="نظام المجزر الآلي المتكامل ERP", layout="wide", page_icon="🏭")

# تفعيل اللغة العربية (RTL) وتنسيقات CSS احترافية
st.markdown("""
<style>
    .main {direction: rtl; font-family: 'Tajawal', sans-serif;}
    h1, h2, h3 {text-align: right; font-family: 'Tajawal', sans-serif;}
    .stDataFrame {direction: rtl;}
    div[class*="stSelectbox"] label {text-align: right;}
    div[class*="stTextInput"] label {text-align: right;}
    div[class*="stNumberInput"] label {text-align: right;}
    .stMetric {text-align: right; border: 1px solid #e0e0e0; padding: 10px; border-radius: 5px; background-color: #f9f9f9;}
    /* تلوين التنبيهات */
    .success-box {padding: 10px; background-color: #d4edda; color: #155724; border-radius: 5px; text-align: right;}
    .danger-box {padding: 10px; background-color: #f8d7da; color: #721c24; border-radius: 5px; text-align: right;}
</style>
""", unsafe_allow_html=True)

# ==========================================
# 2. إدارة قواعد البيانات (CSV Database)
# ==========================================
# ملفات البيانات
FILES = {
    "suppliers": "db_suppliers_v2.csv",
    "customers": "db_customers_v2.csv",
    "purchases": "db_purchases_v2.csv",
    "production": "db_production_v2.csv",
    "sales": "db_sales_v2.csv",
    "expenses": "db_expenses_v2.csv",
    "partners": "db_partners_v2.csv" # قاعدة بيانات الشركاء والعمال
}

# دالة التحميل
def load_data(key):
    if not os.path.exists(FILES[key]):
        return pd.DataFrame()
    return pd.read_csv(FILES[key])

# دالة الحفظ
def save_data(key, df):
    df.to_csv(FILES[key], index=False)

# تهيئة الملفات الفارغة إذا كانت جديدة
def init_db():
    if not os.path.exists(FILES["expenses"]):
        cols = ["التاريخ", "البند", "المستفيد", "المبلغ", "النوع", "الخزينة", "ملاحظات"]
        save_data("expenses", pd.DataFrame(columns=cols))

init_db()

# القوائم الثابتة (Master Data)
TREASURIES = ["الخزينة الرئيسية", "خزينة المحاسب", "حساب البنك"]
PARTNERS = ["عادل (شريك)", "عبد الرحمن (شريك)", "محمد السيسي (شريك)", "محمود السيسي (شريك)"]
WORKERS = ["محمد (عامل)", "أحمد (عامل)", "علي (سائق)"]
EXPENSE_TYPES = ["مصروف تشغيل", "سلفة راتب", "مسحوبات ملاك", "سداد مورد", "نثريات"]

# ==========================================
# 3. القائمة الجانبية (Sidebar)
# ==========================================
st.sidebar.image("https://cdn-icons-png.flaticon.com/512/1584/1584892.png", width=100)
st.sidebar.title("نظام إدارة المجزر 🏭")
menu = st.sidebar.radio(
    "القوائم الرئيسية:",
    [
        "📊 لوحة القيادة وتحليل الأعمال",
        "🚛 المشتريات والموردين",
        "🔪 الإنتاج والتصنيع",
        "💰 المبيعات والعملاء",
        "💸 الخزينة والمصاريف",
        "📑 كشوف الحسابات (Reports)",
        "📈 القوائم المالية (P&L)"
    ]
)
st.sidebar.markdown("---")
st.sidebar.caption("تم التطوير بواسطة: Gemini AI Assistant v10.0")

# ==========================================
# 4. لوحة القيادة (Business Intelligence)
# ==========================================
if menu == "📊 لوحة القيادة وتحليل الأعمال":
    st.title("لوحة القيادة التنفيذية (Executive Dashboard)")
    
    # تحميل البيانات
    df_s = load_data("sales")
    df_p = load_data("purchases")
    df_e = load_data("expenses")
    
    # حسابات سريعة
    total_sales = df_s['الإجمالي'].sum() if not df_s.empty else 0
    total_purchases = df_p['الإجمالي'].sum() if not df_p.empty else 0
    
    # السيولة الحالية (تقريبي)
    cash_in = df_s['الإجمالي'].sum() if not df_s.empty else 0 # افتراض تحصيل كامل للتبسيط في الداشبورد
    cash_out_purch = df_p['المدفوع'].sum() if not df_p.empty else 0
    cash_out_exp = df_e['المبلغ'].sum() if not df_e.empty else 0
    current_liquidity = cash_in - (cash_out_purch + cash_out_exp)
    
    # مؤشرات الأداء (KPIs)
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("إجمالي المبيعات", f"{total_sales:,.0f} ج.م", delta="YTD")
    col2.metric("إجمالي المشتريات", f"{total_purchases:,.0f} ج.م", delta="-Cost")
    col3.metric("صافي السيولة التقديري", f"{current_liquidity:,.0f} ج.م", delta_color="normal")
    col4.metric("عدد الفواتير", len(df_s) if not df_s.empty else 0)
    
    # الرسم البياني للسيولة (Liquidity Chart)
    st.markdown("### 📉 تحليل التدفقات النقدية")
    if not df_e.empty and not df_s.empty:
        # تجهيز البيانات للرسم
        daily_sales = df_s.groupby('التاريخ')['الإجمالي'].sum().reset_index()
        daily_sales['النوع'] = 'إيرادات'
        daily_sales.rename(columns={'الإجمالي': 'المبلغ'}, inplace=True)
        
        daily_exp = df_e.groupby('التاريخ')['المبلغ'].sum().reset_index()
        daily_exp['النوع'] = 'مصروفات'
        
        chart_df = pd.concat([daily_sales, daily_exp])
        
        fig = px.bar(chart_df, x='التاريخ', y='المبلغ', color='النوع', 
                     title="مقارنة الإيرادات والمصروفات اليومية",
                     color_discrete_map={'إيرادات': '#28a745', 'مصروفات': '#dc3545'},
                     barmode='group')
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("لا توجد بيانات كافية لعرض الرسم البياني.")

# ==========================================
# 5. المشتريات والموردين
# ==========================================
elif menu == "🚛 المشتريات والموردين":
    st.title("إدارة المشتريات (Suppliers & Purchasing)")
    
    tab1, tab2 = st.tabs(["تسجيل فاتورة شراء", "سجل الفواتير"])
    
    with tab1:
        with st.form("buy_form"):
            col1, col2, col3 = st.columns(3)
            date = col1.date_input("التاريخ", date.today())
            supplier = col2.text_input("اسم المورد", placeholder="مثال: مزرعة الوادي") # يمكن استبدالها بقائمة
            lot = col3.text_input("رقم اللوط")
            
            c1, c2, c3 = st.columns(3)
            count = c1.number_input("العدد", min_value=1)
            weight = c2.number_input("الوزن القائم (كجم)")
            price = c3.number_input("سعر الكيلو")
            
            c4, c5 = st.columns(2)
            paid = c4.number_input("المدفوع (عربون)", min_value=0.0)
            treasury = c5.selectbox("خزينة الدفع", TREASURIES)
            
            submitted = st.form_submit_button("حفظ الفاتورة")
            
            if submitted:
                total = weight * price
                remain = total - paid
                avg = weight / count if count else 0
                
                new_row = {"التاريخ": date, "المورد": supplier, "اللوط": lot, 
                           "العدد": count, "الوزن": weight, "متوسط_وزن": avg,
                           "السعر": price, "الإجمالي": total, "المدفوع": paid,
                           "المتبقي": remain, "الخزينة": treasury}
                
                df = load_data("purchases")
                df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
                save_data("purchases", df)
                st.success("تم الحفظ بنجاح!")
                
    with tab2:
        st.dataframe(load_data("purchases"), use_container_width=True)

# ==========================================
# 6. الإنتاج (مع منطق الألوان)
# ==========================================
elif menu == "🔪 الإنتاج والتصنيع":
    st.title("خط الإنتاج والتشغيل (Production Line)")
    
    with st.form("prod_form"):
        st.subheader("مدخلات التشغيل")
        c1, c2, c3 = st.columns(3)
        date = c1.date_input("تاريخ التشغيل", date.today())
        lot_ref = c2.text_input("رقم اللوط المرجعي")
        live_w = c3.number_input("الوزن القائم (كجم)", min_value=0.1)
        
        st.subheader("مخرجات الإنتاج (الصافي)")
        net_w = st.number_input("وزن اللحم الصافي بعد الذبح", min_value=0.0)
        
        st.markdown("---")
        cols = st.columns(7)
        prod_names = ["فرخة كاملة", "بانيه", "وراك", "دبابيس", "أجنحة", "كبد وقوانص", "هياكل"]
        prod_vals = []
        for i, name in enumerate(prod_names):
            val = cols[i].number_input(name, min_value=0.0, key=f"p_{i}")
            prod_vals.append(val)
            
        submitted = st.form_submit_button("تسجيل الإنتاج")
        
        if submitted:
            ratio = (net_w / live_w * 100) if live_w else 0
            total_cuts = sum(prod_vals)
            waste = net_w - total_cuts
            
            # Logic for Colors
            if ratio >= 75:
                st.markdown(f'<div class="success-box">نسبة تصافي ممتازة: {ratio:.2f}%</div>', unsafe_allow_html=True)
            elif ratio < 70:
                st.markdown(f'<div class="danger-box">خطر: نسبة تصافي منخفضة ({ratio:.2f}%) - افحص الهالك!</div>', unsafe_allow_html=True)
            else:
                st.warning(f"نسبة تصافي مقبولة: {ratio:.2f}%")
                
            new_row = {"التاريخ": date, "اللوط": lot_ref, "قائم": live_w, "صافي": net_w,
                       "النسبة": ratio, "إجمالي_مقطعات": total_cuts, "هالك_تقطيع": waste}
            # Add individual products
            for i, name in enumerate(prod_names):
                new_row[name] = prod_vals[i]
                
            df = load_data("production")
            df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
            save_data("production", df)

    st.markdown("### سجل الإنتاج السابق")
    st.dataframe(load_data("production"), use_container_width=True)

# ==========================================
# 7. المبيعات
# ==========================================
elif menu == "💰 المبيعات والعملاء":
    st.title("نقطة البيع (Sales POS)")
    
    with st.form("sales_form"):
        c1, c2, c3 = st.columns(3)
        date = c1.date_input("التاريخ", date.today())
        customer = c2.text_input("اسم العميل")
        treasury = c3.selectbox("خزينة الإيداع", TREASURIES)
        
        c4, c5, c6 = st.columns(3)
        item = c4.selectbox("الصنف", ["فرخة كاملة", "بانيه", "وراك", "دبابيس", "أجنحة", "كبد وقوانص", "هياكل"])
        qty = c5.number_input("الكمية", min_value=0.1)
        price = c6.number_input("سعر البيع", min_value=0.0)
        
        paid = st.number_input("المدفوع من العميل", min_value=0.0)
        
        submitted = st.form_submit_button("إتمام البيع")
        
        if submitted:
            total = qty * price
            remain = total - paid
            
            new_row = {"التاريخ": date, "العميل": customer, "الصنف": item, 
                       "الكمية": qty, "السعر": price, "الإجمالي": total, 
                       "المدفوع": paid, "الآجل": remain, "الخزينة": treasury}
            
            df = load_data("sales")
            df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
            save_data("sales", df)
            st.success(f"تم البيع. الإجمالي: {total} - المتبقي: {remain}")

# ==========================================
# 8. الخزينة والمصاريف
# ==========================================
elif menu == "💸 الخزينة والمصاريف":
    st.title("إدارة النقدية والمصروفات")
    
    with st.form("exp_form"):
        c1, c2 = st.columns(2)
        date = c1.date_input("التاريخ", date.today())
        treasury = c2.selectbox("سحب من خزينة", TREASURIES)
        
        c3, c4 = st.columns(2)
        exp_type = c3.selectbox("نوع الحركة", EXPENSE_TYPES)
        amount = c4.number_input("المبلغ", min_value=0.0)
        
        c5, c6 = st.columns(2)
        # دمج قائمة الشركاء والعمال
        all_beneficiaries = PARTNERS + WORKERS + ["مورد", "عام"]
        beneficiary = c5.selectbox("المستفيد (الاسم)", all_beneficiaries)
        item_desc = c6.text_input("البيان / سبب الصرف")
        
        notes = st.text_area("ملاحظات إضافية")
        
        submitted = st.form_submit_button("تسجيل المصروف")
        
        if submitted:
            new_row = {"التاريخ": date, "البند": item_desc, "المستفيد": beneficiary,
                       "المبلغ": amount, "النوع": exp_type, "الخزينة": treasury, "ملاحظات": notes}
            
            df = load_data("expenses")
            df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
            save_data("expenses", df)
            st.success("تم تسجيل الحركة المالية.")
    
    st.markdown("### سجل المصروفات والمسحوبات")
    st.dataframe(load_data("expenses"), use_container_width=True)

# ==========================================
# 9. التقارير وكشوف الحسابات (Reports Engine)
# ==========================================
elif menu == "📑 كشوف الحسابات (Reports)":
    st.title("مركز التقارير المتقدم")
    
    report_type = st.selectbox("اختر نوع التقرير:", 
                               ["كشف حساب عميل", "كشف حساب مورد", "كشف حساب عامل (سلف ورواتب)", "كشف مسحوبات شريك"])
    
    col_d1, col_d2 = st.columns(2)
    start_d = col_d1.date_input("من تاريخ", date(2025, 1, 1))
    end_d = col_d2.date_input("إلى تاريخ", date(2025, 12, 31))
    
    # -------------------------------
    # 1. كشف حساب عميل
    # -------------------------------
    if report_type == "كشف حساب عميل":
        df_s = load_data("sales")
        if not df_s.empty:
            customers = df_s['العميل'].unique()
            selected_cust = st.selectbox("اختر العميل", customers)
            
            # الفلترة
            df_s['التاريخ'] = pd.to_datetime(df_s['التاريخ']).dt.date
            mask = (df_s['العميل'] == selected_cust) & (df_s['التاريخ'] >= start_d) & (df_s['التاريخ'] <= end_d)
            filtered = df_s[mask]
            
            st.markdown(f"### كشف حركة العميل: {selected_cust}")
            st.dataframe(filtered)
            
            total_debt = filtered['الآجل'].sum()
            st.metric("إجمالي المديونية المتبقية على العميل", f"{total_debt:,.2f} ج.م")

    # -------------------------------
    # 2. كشف حساب مورد
    # -------------------------------
    elif report_type == "كشف حساب مورد":
        df_p = load_data("purchases")
        if not df_p.empty:
            suppliers = df_p['المورد'].unique()
            selected_sup = st.selectbox("اختر المورد", suppliers)
            
            df_p['التاريخ'] = pd.to_datetime(df_p['التاريخ']).dt.date
            mask = (df_p['المورد'] == selected_sup) & (df_p['التاريخ'] >= start_d) & (df_p['التاريخ'] <= end_d)
            filtered = df_p[mask]
            
            st.markdown(f"### كشف حركة المورد: {selected_sup}")
            st.dataframe(filtered)
            
            total_remain = filtered['المتبقي'].sum()
            st.metric("إجمالي المبلغ المستحق للمورد", f"{total_remain:,.2f} ج.م")

    # -------------------------------
    # 3. كشف حساب عامل (سلف)
    # -------------------------------
    elif report_type == "كشف حساب عامل (سلف ورواتب)":
        df_e = load_data("expenses")
        if not df_e.empty:
            # تصفية العمال فقط
            workers_only = [w for w in df_e['المستفيد'].unique() if "عامل" in str(w) or "سائق" in str(w)]
            selected_worker = st.selectbox("اختر العامل", workers_only if workers_only else WORKERS)
            
            df_e['التاريخ'] = pd.to_datetime(df_e['التاريخ']).dt.date
            mask = (df_e['المستفيد'] == selected_worker) & (df_e['التاريخ'] >= start_d) & (df_e['التاريخ'] <= end_d)
            filtered = df_e[mask]
            
            st.markdown(f"### سجل حركة العامل: {selected_worker}")
            st.dataframe(filtered)
            
            total_loans = filtered[filtered['النوع'] == 'سلفة راتب']['المبلغ'].sum()
            total_salary = filtered[filtered['النوع'] == 'رواتب']['المبلغ'].sum() # إذا كان يتم صرف الراتب
            
            c1, c2 = st.columns(2)
            c1.metric("إجمالي السلف المسحوبة", f"{total_loans:,.2f} ج.م")
            
    # -------------------------------
    # 4. كشف مسحوبات شريك
    # -------------------------------
    elif report_type == "كشف مسحوبات شريك":
        df_e = load_data("expenses")
        if not df_e.empty:
            partners_only = [p for p in df_e['المستفيد'].unique() if "شريك" in str(p)]
            selected_partner = st.selectbox("اختر الشريك", partners_only if partners_only else PARTNERS)
            
            df_e['التاريخ'] = pd.to_datetime(df_e['التاريخ']).dt.date
            mask = (df_e['المستفيد'] == selected_partner) & (df_e['التاريخ'] >= start_d) & (df_e['التاريخ'] <= end_d) & (df_e['النوع'] == 'مسحوبات ملاك')
            filtered = df_e[mask]
            
            st.markdown(f"### سجل مسحوبات الشريك: {selected_partner}")
            st.dataframe(filtered)
            
            total_w = filtered['المبلغ'].sum()
            st.metric("إجمالي المسحوبات الشخصية", f"{total_w:,.2f} ج.م")

# ==========================================
# 10. القوائم المالية (P&L & Analysis)
# ==========================================
elif menu == "📈 القوائم المالية (P&L)":
    st.title("القوائم المالية وتحليل الأرباح")
    
    col1, col2 = st.columns(2)
    start_date = col1.date_input("بداية الفترة المالية", date(2025, 1, 1))
    end_date = col2.date_input("نهاية الفترة المالية", date(2025, 12, 31))
    
    if st.button("إعداد القوائم المالية"):
        # تحميل وتجهيز البيانات
        df_s = load_data("sales")
        df_p = load_data("purchases")
        df_e = load_data("expenses")
        
        # تحويل التواريخ
        for df in [df_s, df_p, df_e]:
            if not df.empty:
                df['التاريخ'] = pd.to_datetime(df['التاريخ']).dt.date

        # الفلترة بالفترة الزمنية
        fs_s = df_s[(df_s['التاريخ'] >= start_date) & (df_s['التاريخ'] <= end_date)] if not df_s.empty else df_s
        fs_p = df_p[(df_p['التاريخ'] >= start_date) & (df_p['التاريخ'] <= end_date)] if not df_p.empty else df_p
        fs_e = df_e[(df_e['التاريخ'] >= start_date) & (df_e['التاريخ'] <= end_date)] if not df_e.empty else df_e

        # الحسابات
        revenue = fs_s['الإجمالي'].sum() if not fs_s.empty else 0
        cogs = fs_p['الإجمالي'].sum() if not fs_p.empty else 0
        gross_profit = revenue - cogs
        
        operating_expenses = fs_e[fs_e['النوع'] == 'مصروف تشغيل']['المبلغ'].sum() if not fs_e.empty else 0
        net_profit = gross_profit - operating_expenses
        
        # عرض قائمة الدخل
        st.markdown("""---""")
        st.subheader("1. قائمة الدخل (Income Statement)")
        
        col_res1, col_res2, col_res3 = st.columns(3)
        col_res1.metric("إجمالي المبيعات (Revenue)", f"{revenue:,.2f}")
        col_res2.metric("تكلفة المبيعات (COGS)", f"{cogs:,.2f}")
        col_res3.metric("مجمل الربح (Gross Profit)", f"{gross_profit:,.2f}", delta_color="normal")
        
        st.markdown(f"**(-) مصاريف التشغيل:** {operating_expenses:,.2f}")
        
        final_col = st.columns(1)[0]
        final_col.metric("صافي الربح / الخسارة (Net Profit)", f"{net_profit:,.2f}", 
                         delta=f"{net_profit:,.2f}", delta_color="normal")

        # تحليل ذمة الشركاء (Equity Analysis)
        st.markdown("""---""")
        st.subheader("2. توزيعات الأرباح والمسحوبات (Equity & Withdrawals)")
        
        if not fs_e.empty:
            # عائلة عادل
            adel_fam = fs_e[fs_e['المستفيد'].isin(["عادل (شريك)", "عبد الرحمن (شريك)"])]
            adel_w = adel_fam[adel_fam['النوع'] == 'مسحوبات ملاك']['المبلغ'].sum()
            
            # عائلة السيسي
            sisi_fam = fs_e[fs_e['المستفيد'].isin(["محمد السيسي (شريك)", "محمود السيسي (شريك)"])]
            sisi_w = sisi_fam[sisi_fam['النوع'] == 'مسحوبات ملاك']['المبلغ'].sum()
            
            c1, c2 = st.columns(2)
            c1.warning(f"🏠 مسحوبات عائلة عادل: {adel_w:,.2f} ج.م")
            c2.warning(f"🏠 مسحوبات عائلة السيسي: {sisi_w:,.2f} ج.م")
            
            # رسم بياني للمسحوبات
            equity_data = pd.DataFrame({
                'العائلة': ['عائلة عادل', 'عائلة السيسي'],
                'المسحوبات': [adel_w, sisi_w]
            })
            fig = px.pie(equity_data, names='العائلة', values='المسحوبات', title='نسبة المسحوبات بين العائلات')
            st.plotly_chart(fig, use_container_width=True)
