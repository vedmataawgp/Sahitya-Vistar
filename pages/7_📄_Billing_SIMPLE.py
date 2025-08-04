import streamlit as st
import sys
import os
import base64
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db_manager import DatabaseManager
from utils.helpers import show_success, show_error, format_currency, format_date, searchable_selectbox

st.set_page_config(page_title="📄 Billing", page_icon="📄", layout="wide")

# Compact CSS
st.markdown("""
<style>
.help-box {background: #e8f5e8; padding: 0.8rem; border-radius: 8px; margin: 0.5rem 0; border-left: 3px solid #4caf50;}
.step-box {background: #fff3e0; padding: 0.8rem; border-radius: 8px; margin: 0.5rem 0; border-left: 3px solid #ff9800;}
.invoice-card {background: #f8f9fa; padding: 1rem; border-radius: 8px; margin: 0.5rem 0; border: 1px solid #dee2e6;}
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def get_database():
    conn_str = "postgresql://neondb_owner:npg_R81aBEUPvtMC@ep-fragrant-tooth-a1j6h75o-pooler.ap-southeast-1.aws.neon.tech/neondb?sslmode=require"
    return DatabaseManager(conn_str)

db = get_database()

# Banner
def get_base64_image(image_path):
    with open(image_path, "rb") as img_file:
        return base64.b64encode(img_file.read()).decode()

img_data = get_base64_image("static/images/logo.png")
st.markdown(f"""
<div style="background: linear-gradient(90deg, #ffe600 0%, #ff9100 60%, #ff0000 100%); padding: 1.5rem; border-radius: 10px; margin-bottom: 2rem; color: white; display: flex; align-items: center;">
    <div style="flex: 1;">
        <img src="data:image/png;base64,{img_data}" width="80" style="border-radius: 5px;" />
    </div>
    <div style="flex: 6; text-align: center;">
        <h1 style="font-size: 6rem; font-weight: bold; font-family: 'Adobe Devanagari', 'Noto Sans Devanagari', sans-serif; margin: 0;">प्रान्तीय युवा प्रकोष्ठ - सुल्तानपुर</h1>
        <p style="margin: 0; font-size: 2rem; font-family: 'Adobe Devanagari', 'Noto Sans Devanagari', 'Mangal', Arial, sans-serif;">पुस्तक स्टॉक व बिक्री रिपोर्ट डैशबोर्ड</p>
    </div>
</div>
""", unsafe_allow_html=True)

# Header
st.markdown('<h2 style="margin: 0; padding: 0.5rem 0; color: #2c3e50;">📄 Billing Management</h2>', unsafe_allow_html=True)

# Get companies
companies = db.get_all_companies()
if not companies:
    st.error("❌ No companies found! Please add a company first.")
    if st.button("🏢 Add Company", use_container_width=True):
        st.switch_page("pages/2_🏢_Companies.py")
    st.stop()

# Company Selection
company_names = [comp['name'] for comp in companies]
if len(companies) == 1:
    selected_company_name = company_names[0]
    st.markdown(f'<div style="background: #e8f5e8; padding: 0.5rem; border-radius: 5px; margin: 0.5rem 0; font-size: 0.9rem;"><strong>Company:</strong> {selected_company_name}</div>', unsafe_allow_html=True)
else:
    selected_company_name = st.selectbox("Company:", company_names)

selected_company = next(comp for comp in companies if comp['name'] == selected_company_name)
company_id = selected_company['id']

# Action Selection
col1, col2, col3, col4 = st.columns(4)
with col1:
    if st.button("📄 Generate Invoice", use_container_width=True):
        st.session_state.action = "generate"
with col2:
    if st.button("📋 View Invoices", use_container_width=True):
        st.session_state.action = "view"
with col3:
    if st.button("🎨 Templates", use_container_width=True):
        st.session_state.action = "templates"
with col4:
    if st.button("📊 Statistics", use_container_width=True):
        st.session_state.action = "stats"

if 'action' not in st.session_state:
    st.session_state.action = "generate"

action = st.session_state.action

# GENERATE INVOICE
if action == "generate":
    st.markdown('<div class="step-box"><strong>📄 Generate Invoice</strong> - Select a sale to create invoice</div>', unsafe_allow_html=True)
    
    # Get sales
    sales = db.get_sales_by_company(company_id)
    
    if not sales:
        st.warning("No sales found. Please create a sale first.")
        if st.button("💰 Go to Sales", use_container_width=True):
            st.switch_page("pages/6_💰_Sales_SIMPLE.py")
        st.stop()
    
    # Handle view_sale_id from session state
    view_sale_id = st.session_state.get('view_sale_id', None)
    
    if view_sale_id:
        selected_sale = next((sale for sale in sales if sale['id'] == view_sale_id), None)
        if selected_sale:
            st.info(f"📋 Generating invoice for: **{selected_sale['invoice_no']}**")
        if 'view_sale_id' in st.session_state:
            del st.session_state.view_sale_id
    else:
        # Sale selection with search
        sale_options = [f"{sale['invoice_no']} - {sale.get('customer_name', 'Walk-in')} - ₹{sale['final_amount']}" for sale in sales]
        selected_sale_option = searchable_selectbox(
            "Select sale for invoice:",
            sale_options,
            placeholder="Search by invoice number or customer name..."
        )
        selected_sale = sales[sale_options.index(selected_sale_option)] if selected_sale_option else None
    
    if selected_sale:
        
        # Get sale details
        sale_details = db.get_sale_details(selected_sale['id'])
        sale = sale_details['sale']
        items = sale_details['items']
        company = db.get_company_by_id(sale['company_id'])
        customer = db.get_customer_by_id(sale['customer_id']) if sale.get('customer_id') else None
        
        # Invoice Preview
        st.markdown("#### 📋 Invoice Preview")
        
        with st.container():
            # Company & Invoice Info
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Company Information:**")
                st.write(f"📍 {company['name']}")
                if company.get('address'):
                    st.write(f"🏠 {company['address']}")
                if company.get('phone'):
                    st.write(f"📞 {company['phone']}")
                if company.get('email'):
                    st.write(f"📧 {company['email']}")
            
            with col2:
                st.markdown("**Invoice Details:**")
                st.write(f"📄 Invoice: {sale['invoice_no']}")
                st.write(f"📅 Date: {format_date(sale['sale_date'])}")
                st.write(f"💳 Status: {sale.get('payment_status', 'N/A')}")
            
            # Customer Info
            if customer:
                st.markdown("**Customer Information:**")
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"👤 {customer['name']}")
                    if customer.get('phone'):
                        st.write(f"📞 {customer['phone']}")
                with col2:
                    if customer.get('email'):
                        st.write(f"📧 {customer['email']}")
                    if customer.get('address'):
                        st.write(f"🏠 {customer['address']}")
            else:
                st.info("👤 Walk-in Customer")
            
            # Items
            st.markdown("**Items:**")
            items_data = []
            for i, item in enumerate(items, 1):
                items_data.append({
                    'S.No.': i,
                    'Book': item['book_name'],
                    'Qty': item['quantity'],
                    'Rate': f"₹{item['price_per_unit']}",
                    'Amount': f"₹{item['total_price']}"
                })
            
            if items_data:
                st.dataframe(items_data, use_container_width=True, hide_index=True)
            
            # Summary
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Subtotal", f"₹{sale['total_amount']}")
            with col2:
                st.metric("Discount", f"₹{sale.get('discount', 0)}")
            with col3:
                st.metric("Final Amount", f"₹{sale['final_amount']}")
        
        # Print/Download Button
        if st.button("🖨️ Print/Download Invoice", use_container_width=True, type="primary"):
            invoice_url = f"http://127.0.0.1:5001/invoice.html?invoice_id={sale['invoice_no']}"
            st.markdown(f'<meta http-equiv="refresh" content="0; url={invoice_url}" />', unsafe_allow_html=True)

# VIEW INVOICES
elif action == "view":
    st.markdown('<div class="step-box"><strong>📋 Invoice History</strong> - All your invoices</div>', unsafe_allow_html=True)
    
    sales = db.get_sales_by_company(company_id)
    
    if sales:
        # Search and filters
        col1, col2 = st.columns([3, 1])
        
        with col1:
            search_term = st.text_input("🔍 Search invoices:", placeholder="Invoice number or customer name")
        
        with col2:
            date_filter = st.selectbox("Date Range", ["All Time", "This Month", "Last 30 Days", "This Year"])
        
        # Filter sales
        filtered_sales = sales
        
        if search_term:
            filtered_sales = [
                sale for sale in filtered_sales
                if search_term.lower() in sale['invoice_no'].lower()
                or search_term.lower() in sale.get('customer_name', '').lower()
            ]
        
        if date_filter != "All Time":
            today = datetime.now().date()
            if date_filter == "This Month":
                filter_date = today.replace(day=1)
            elif date_filter == "Last 30 Days":
                import pandas as pd
                filter_date = today - pd.Timedelta(days=30)
            elif date_filter == "This Year":
                filter_date = today.replace(month=1, day=1)
            
            filtered_sales = [
                sale for sale in filtered_sales
                if sale.get('sale_date') and
                datetime.strptime(str(sale['sale_date']), '%Y-%m-%d').date() >= filter_date
            ]
        
        st.write(f"📊 Found **{len(filtered_sales)}** invoices")
        
        # Display invoices with actions
        for sale in filtered_sales:
            status_icon = "✅" if sale.get('payment_status') == 'Completed' else "⏳"
            
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown(f"""
                <div class="invoice-card">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <strong>{status_icon} {sale['invoice_no']}</strong><br>
                            <small>{sale.get('customer_name', 'Walk-in Customer')} • {format_date(sale['sale_date'])}</small>
                        </div>
                        <div style="text-align: right;">
                            <strong>₹{sale['final_amount']}</strong><br>
                            <small>{sale.get('payment_status', 'N/A')}</small>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                if st.button(f"📄 View", key=f"view_{sale['id']}"):
                    st.session_state.view_sale_id = sale['id']
                    st.session_state.action = "generate"
                    st.rerun()
    else:
        st.info("No invoices found. Create sales to generate invoices.")

# STATISTICS
elif action == "stats":
    st.markdown('<div class="step-box"><strong>📊 Billing Statistics</strong> - Your invoice summary</div>', unsafe_allow_html=True)
    
    sales = db.get_sales_by_company(company_id)
    
    if sales:
        total_invoices = len(sales)
        total_revenue = sum(sale['final_amount'] for sale in sales)
        paid_invoices = len([sale for sale in sales if sale.get('payment_status') == 'Completed'])
        pending_invoices = total_invoices - paid_invoices
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("📄 Total Invoices", total_invoices)
        with col2:
            st.metric("💰 Total Revenue", f"₹{total_revenue:,.0f}")
        with col3:
            st.metric("✅ Paid", paid_invoices)
        with col4:
            st.metric("⏳ Pending", pending_invoices)
        
        # Recent invoices
        st.markdown("#### Recent Invoices")
        recent_sales = sorted(sales, key=lambda x: x.get('sale_date', ''), reverse=True)[:5]
        
        for sale in recent_sales:
            st.markdown(f"""
            <div style="background: #f8f9fa; padding: 0.8rem; border-radius: 8px; margin: 0.3rem 0;">
                <strong>{sale['invoice_no']}</strong> - {sale.get('customer_name', 'Walk-in')} - ₹{sale['final_amount']}
                <br><small>{format_date(sale['sale_date'])}</small>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No billing data available.")

# TEMPLATES
elif action == "templates":
    st.markdown('<div class="step-box"><strong>🎨 Invoice Templates</strong> - Customize your invoices</div>', unsafe_allow_html=True)
    
    st.info("🚧 Template customization features coming soon!")
    
    # Sample template preview
    st.markdown("#### Current Template Preview")
    
    sample_data = {
        'company': {'name': 'Sample Book Store', 'address': '123 Book Street', 'phone': '+91 98765 43210'},
        'customer': {'name': 'John Doe', 'phone': '+91 87654 32109'},
        'invoice': {'invoice_no': 'INV-001-000001', 'date': '2024-01-15', 'total': 1000}
    }
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Company Information:**")
        st.write(f"🏢 {sample_data['company']['name']}")
        st.write(f"🏠 {sample_data['company']['address']}")
        st.write(f"📞 {sample_data['company']['phone']}")
    
    with col2:
        st.markdown("**Invoice Details:**")
        st.write(f"📄 {sample_data['invoice']['invoice_no']}")
        st.write(f"📅 {sample_data['invoice']['date']}")
        st.write(f"💰 ₹{sample_data['invoice']['total']}")
    
    # Template settings
    st.markdown("#### Template Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        color_scheme = st.selectbox("Color Scheme", ["Blue (Default)", "Green", "Red", "Orange"])
        font_style = st.selectbox("Font Style", ["Arial (Default)", "Times New Roman", "Helvetica"])
    
    with col2:
        include_logo = st.checkbox("Include Company Logo", value=True)
        include_watermark = st.checkbox("Include Watermark", value=False)
    
    footer_text = st.text_area(
        "Invoice Footer Text",
        value="Terms & Conditions:\n1. Payment due within 30 days\n2. Goods once sold will not be taken back\n3. Subject to jurisdiction only"
    )
    
    if st.button("💾 Save Template Settings", use_container_width=True):
        st.success("✅ Template settings saved! (Feature coming soon)")