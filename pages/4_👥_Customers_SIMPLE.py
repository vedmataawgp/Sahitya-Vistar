import streamlit as st
import pandas as pd
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db_manager import DatabaseManager
from models.customer import Customer
from utils.helpers import show_success, show_error, validate_email, validate_phone

st.set_page_config(page_title="👥 Customers", page_icon="👥", layout="wide")

# Professional CSS with Bootstrap Icons
st.markdown("""
<link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.10.0/font/bootstrap-icons.css" rel="stylesheet">
<style>
.help-box {background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 1.5rem; border-radius: 15px; margin: 1rem 0;}
.step-box {background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); color: white; padding: 1.5rem; border-radius: 15px; margin: 1rem 0;}
.customer-card {
    background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%);
    border-radius: 20px;
    padding: 1.5rem;
    margin: 1rem 0;
    box-shadow: 0 10px 30px rgba(0,0,0,0.1);
    border: 1px solid rgba(255,255,255,0.2);
    transition: transform 0.3s ease;
}
.customer-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 15px 40px rgba(0,0,0,0.15);
}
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

import base64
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
st.title("👥 Customer Management - Made Simple!")
st.markdown('<div class="help-box"><h3>🎯 What can you do here?</h3>• View all your customers<br>• Add new customers easily<br>• Edit customer details<br>• View purchase history</div>', unsafe_allow_html=True)

# Get companies
companies = db.get_all_companies()
if not companies:
    st.error("❌ No companies found! Please add a company first.")
    if st.button("🏢 Add Company", use_container_width=True):
        st.switch_page("pages/2_🏢_Companies.py")
    st.stop()

# Company Selection
st.markdown("### Step 1: Choose Your Company")
company_names = [comp['name'] for comp in companies]
if len(companies) == 1:
    selected_company_name = company_names[0]
    st.success(f"✅ Working with: **{selected_company_name}**")
else:
    selected_company_name = st.selectbox("Select your company:", company_names)

selected_company = next(comp for comp in companies if comp['name'] == selected_company_name)
company_id = selected_company['id']

# Action Selection
st.markdown("### Step 2: What Do You Want To Do?")
col1, col2, col3, col4 = st.columns(4)

with col1:
    if st.button("👀 VIEW CUSTOMERS", use_container_width=True):
        st.session_state.action = "view"
with col2:
    if st.button("➕ ADD CUSTOMER", use_container_width=True):
        st.session_state.action = "add"
with col3:
    if st.button("✏️ EDIT CUSTOMER", use_container_width=True):
        st.session_state.action = "edit"
with col4:
    if st.button("📊 VIEW HISTORY", use_container_width=True):
        st.session_state.action = "history"

if 'action' not in st.session_state:
    st.session_state.action = "view"

action = st.session_state.action

# Get customers for this company
customers = db.get_customers_by_company(company_id)

# VIEW CUSTOMERS
if action == "view":
    st.markdown('<div class="step-box"><h3>👥 Viewing Customers</h3>Here are all your customers</div>', unsafe_allow_html=True)
    
    if customers:
        # Simple search
        search = st.text_input("🔍 Search customers:", placeholder="Type customer name, phone, or email...")
        
        if search:
            search_lower = search.lower()
            filtered_customers = [
                customer for customer in customers
                if search_lower in customer.get('name', '').lower()
                or search_lower in customer.get('phone', '').lower()
                or search_lower in customer.get('email', '').lower()
            ]
        else:
            filtered_customers = customers
        
        st.write(f"📊 Found **{len(filtered_customers)}** customers")
        
        # Display customers in compact grid
        cols = st.columns(4)
        for i, customer in enumerate(filtered_customers):
            with cols[i % 4]:
                st.markdown(f"""
                <div style="
                    background: linear-gradient(135deg, #90EE90 0%, #FFD700 50%, #FFFFFF 100%);
                    border-radius: 15px;
                    padding: 1rem;
                    margin: 0.5rem 0;
                    box-shadow: 0 5px 15px rgba(0,0,0,0.1);
                    border: 2px solid #8B0000;
                    height: 140px;
                    position: relative;
                    transition: transform 0.3s ease;
                " onmouseover="this.style.transform='scale(1.05)'" onmouseout="this.style.transform='scale(1)'">
                    <h4 style="margin: 0 0 0.3rem 0; color: #8B0000; font-size: 1.1rem; font-weight: bold;"><i class="bi bi-person-fill"></i> {customer.get('name', 'Unknown')[:20]}{'...' if len(str(customer.get('name', ''))) > 20 else ''}</h4>
                    <p style="margin: 0.2rem 0; color: #8B0000; font-size: 0.9rem;"><i class="bi bi-telephone-fill"></i> {customer.get('phone', 'No phone')[:15]}</p>
                    <p style="margin: 0.2rem 0; color: #8B0000; font-size: 0.9rem;"><i class="bi bi-envelope-fill"></i> {customer.get('email', 'No email')[:20]}{'...' if len(str(customer.get('email', ''))) > 20 else ''}</p>
                    <div style="position: absolute; bottom: 8px; right: 8px; background: rgba(139,0,0,0.1); padding: 0.2rem 0.4rem; border-radius: 8px;">
                        <span style="color: #8B0000; font-size: 0.7rem; font-weight: bold;">GST: {customer.get('gst_no', 'N/A')[:8]}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.info("📝 No customers found. Add your first customer!")

# ADD CUSTOMER
elif action == "add":
    st.markdown('<div class="step-box"><h3>➕ Adding New Customer</h3>Fill the form below to add a customer</div>', unsafe_allow_html=True)
    
    with st.form("add_customer"):
        st.markdown("#### 📝 Customer Details")
        
        # Required field
        customer_name = st.text_input("👤 Customer Name *", placeholder="Enter customer name (Required)")
        
        # Optional fields
        st.markdown("##### Optional Information:")
        col1, col2 = st.columns(2)
        
        with col1:
            phone = st.text_input("📞 Phone Number", placeholder="Customer phone number")
            email = st.text_input("📧 Email Address", placeholder="customer@example.com")
        
        with col2:
            gst_no = st.text_input("🏛️ GST Number", placeholder="GST number (if applicable)")
        
        address = st.text_area("🏠 Address", placeholder="Customer's complete address")
        
        if st.form_submit_button("✨ ADD CUSTOMER", use_container_width=True):
            if not customer_name.strip():
                show_error("Customer name is required!")
            else:
                # Validate email and phone if provided
                errors = []
                if email and not validate_email(email):
                    errors.append("Invalid email format")
                if phone and not validate_phone(phone):
                    errors.append("Invalid phone number format")
                
                if errors:
                    for error in errors:
                        show_error(error)
                else:
                    customer = Customer(
                        company_id=company_id,
                        name=customer_name.strip(),
                        phone=phone.strip(),
                        email=email.strip(),
                        address=address.strip(),
                        gst_no=gst_no.strip()
                    )
                    
                    if db.add_customer(customer.to_dict()):
                        show_success(f"✅ Customer '{customer_name}' added successfully!")
                        st.balloons()
                        st.rerun()
                    else:
                        show_error("Failed to add customer. Please try again.")

# EDIT CUSTOMER
elif action == "edit":
    st.markdown('<div class="step-box"><h3>✏️ Editing Customer</h3>Select and modify customer details</div>', unsafe_allow_html=True)
    
    if customers:
        # Search for customer to edit
        edit_search = st.text_input("🔍 Search customer to edit:", placeholder="Type customer name, phone, or email...")
        
        if edit_search:
            search_lower = edit_search.lower()
            filtered_customers = [
                customer for customer in customers
                if search_lower in customer.get('name', '').lower()
                or search_lower in customer.get('phone', '').lower()
                or search_lower in customer.get('email', '').lower()
            ]
        else:
            filtered_customers = customers
        
        if not filtered_customers:
            st.info("No customers match your search.")
        else:
            customer_options = [f"{customer['name']} - {customer.get('phone', 'No phone')}" for customer in filtered_customers]
            selected_customer_name = st.selectbox("👤 Select customer to edit:", customer_options)
            selected_customer = filtered_customers[customer_options.index(selected_customer_name)]
        
        if selected_customer_name:
            selected_customer = customers[customer_options.index(selected_customer_name)]
            
            with st.form("edit_customer"):
                st.markdown(f"#### Editing: {selected_customer['name']}")
                
                customer_name = st.text_input("👤 Customer Name", value=selected_customer['name'])
                
                col1, col2 = st.columns(2)
                with col1:
                    phone = st.text_input("📞 Phone", value=selected_customer.get('phone', ''))
                    email = st.text_input("📧 Email", value=selected_customer.get('email', ''))
                
                with col2:
                    gst_no = st.text_input("🏛️ GST Number", value=selected_customer.get('gst_no', ''))
                
                address = st.text_area("🏠 Address", value=selected_customer.get('address', ''))
                
                if st.form_submit_button("💾 UPDATE CUSTOMER", use_container_width=True):
                    # Validate
                    errors = []
                    if email and not validate_email(email):
                        errors.append("Invalid email format")
                    if phone and not validate_phone(phone):
                        errors.append("Invalid phone number format")
                    
                    if errors:
                        for error in errors:
                            show_error(error)
                    else:
                        updated_customer = Customer(
                            id=selected_customer['id'],
                            company_id=company_id,
                            name=customer_name.strip(),
                            phone=phone.strip(),
                            email=email.strip(),
                            address=address.strip(),
                            gst_no=gst_no.strip()
                        )
                        
                        if db.update_customer(selected_customer['id'], updated_customer.to_dict()):
                            show_success("✅ Customer updated successfully!")
                            st.rerun()
                        else:
                            show_error("Failed to update customer.")
    else:
        st.info("No customers to edit. Add some customers first!")

# VIEW HISTORY
elif action == "history":
    st.markdown('<div class="step-box"><h3>📊 Customer History</h3>View customer purchase history</div>', unsafe_allow_html=True)
    
    if customers:
        # Search for customer history
        history_search = st.text_input("🔍 Search customer for history:", placeholder="Type customer name, phone, or email...")
        
        if history_search:
            search_lower = history_search.lower()
            filtered_customers = [
                customer for customer in customers
                if search_lower in customer.get('name', '').lower()
                or search_lower in customer.get('phone', '').lower()
                or search_lower in customer.get('email', '').lower()
            ]
        else:
            filtered_customers = customers
        
        if not filtered_customers:
            st.info("No customers match your search.")
        else:
            customer_options = [f"{customer['name']} - {customer.get('phone', 'No phone')}" for customer in filtered_customers]
            selected_customer_name = st.selectbox("👤 Select customer:", customer_options)
            selected_customer = filtered_customers[customer_options.index(selected_customer_name)]
        
        if selected_customer_name:
            selected_customer = customers[customer_options.index(selected_customer_name)]
            
            # Get customer sales
            all_sales = db.get_sales_by_company(company_id)
            customer_sales = [sale for sale in all_sales if sale.get('customer_id') == selected_customer['id']]
            
            # Customer info card
            st.markdown(f"""
            <div class="customer-card">
                <h3 style="margin: 0; color: #2c3e50;">👤 {selected_customer['name']}</h3>
                <p style="margin: 0.5rem 0; color: #34495e;">📞 {selected_customer.get('phone', 'No phone')} | 📧 {selected_customer.get('email', 'No email')}</p>
            </div>
            """, unsafe_allow_html=True)
            
            if customer_sales:
                # Summary metrics
                total_purchases = len(customer_sales)
                total_amount = sum(sale['final_amount'] for sale in customer_sales)
                
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("🛒 Total Purchases", total_purchases)
                with col2:
                    st.metric("💰 Total Amount", f"₹{total_amount:,.0f}")
                
                # Purchase history
                st.markdown("#### 📋 Purchase History")
                for sale in customer_sales:
                    status_color = "🟢" if sale.get('payment_status') == 'Completed' else "🟡"
                    st.markdown(f"""
                    <div style="background: #f8f9fa; padding: 1rem; border-radius: 10px; margin: 0.5rem 0; border-left: 4px solid #007bff;">
                        <div style="display: flex; justify-content: space-between;">
                            <div>
                                <strong>📄 {sale['invoice_no']}</strong> - {sale.get('sale_date', 'N/A')}
                            </div>
                            <div>
                                <strong>₹{sale['final_amount']}</strong> {status_color}
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("This customer has no purchase history yet.")
    else:
        st.info("No customers available.")

# Quick Stats
if customers:
    st.markdown("---")
    st.markdown("### 📊 Quick Stats")
    
    # Get sales data
    all_sales = db.get_sales_by_company(company_id)
    customers_with_purchases = len(set(sale.get('customer_id') for sale in all_sales if sale.get('customer_id')))
    total_customer_revenue = sum(sale['final_amount'] for sale in all_sales if sale.get('customer_id'))
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("👥 Total Customers", len(customers))
    with col2:
        st.metric("🛒 Active Customers", customers_with_purchases)
    with col3:
        st.metric("💰 Customer Revenue", f"₹{total_customer_revenue:,.0f}")