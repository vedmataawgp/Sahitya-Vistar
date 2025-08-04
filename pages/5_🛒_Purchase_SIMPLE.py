import streamlit as st
import pandas as pd
from datetime import datetime, date
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db_manager import DatabaseManager
from utils.helpers import show_success, show_error, format_currency, get_category_color

st.set_page_config(page_title="🛒 Purchase", page_icon="🛒", layout="wide")

# Professional CSS with Bootstrap Icons
st.markdown("""
<link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.10.0/font/bootstrap-icons.css" rel="stylesheet">
<style>
.help-box {background: linear-gradient(135deg, #28a745 0%, #20c997 100%); color: white; padding: 1.5rem; border-radius: 15px; margin: 1rem 0;}
.step-box {background: linear-gradient(135deg, #17a2b8 0%, #6f42c1 100%); color: white; padding: 1.5rem; border-radius: 15px; margin: 1rem 0;}
.purchase-card {
    background: linear-gradient(135deg, #ffeaa7 0%, #fab1a0 100%);
    border-radius: 20px;
    padding: 1.5rem;
    margin: 1rem 0;
    box-shadow: 0 10px 30px rgba(0,0,0,0.1);
    border: 1px solid rgba(255,255,255,0.2);
    transition: transform 0.3s ease;
}
.purchase-card:hover {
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
st.title("🛒 Purchase Management - Made Simple!")
st.markdown('<div class="help-box"><h3>🎯 What can you do here?</h3>• View all your purchases<br>• Record new purchases easily<br>• Track purchase history<br>• Manage supplier information</div>', unsafe_allow_html=True)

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
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("👀 VIEW PURCHASES", use_container_width=True):
        st.session_state.action = "view"
with col2:
    if st.button("➕ RECORD PURCHASE", use_container_width=True):
        st.session_state.action = "add"
with col3:
    if st.button("📊 PURCHASE ANALYTICS", use_container_width=True):
        st.session_state.action = "analytics"

if 'action' not in st.session_state:
    st.session_state.action = "view"

action = st.session_state.action

# Get books and purchases for this company
books = db.get_books_by_company(company_id)
purchases = db.get_purchases_by_company(company_id)

# VIEW PURCHASES
if action == "view":
    st.markdown('<div class="step-box"><h3>📋 Viewing Purchases</h3>Here are all your purchase records</div>', unsafe_allow_html=True)
    
    if purchases:
        # Simple search
        search = st.text_input("🔍 Search purchases:", placeholder="Type book name, supplier, or notes...")
        
        if search:
            search_lower = search.lower()
            filtered_purchases = [
                purchase for purchase in purchases
                if search_lower in purchase.get('book_name', '').lower()
                or search_lower in purchase.get('supplier_name', '').lower()
                or search_lower in purchase.get('notes', '').lower()
            ]
        else:
            filtered_purchases = purchases
        
        st.write(f"📊 Found **{len(filtered_purchases)}** purchase records")
        
        # Display purchases in 3-column grid
        cols = st.columns(3)
        for i, purchase in enumerate(filtered_purchases):
            with cols[i % 3]:
                st.markdown(f"""
                <div style="
                    background: linear-gradient(135deg, #ffeaa7 0%, #fab1a0 100%);
                    border-radius: 15px;
                    padding: 1rem;
                    margin: 0.5rem 0;
                    box-shadow: 0 5px 15px rgba(0,0,0,0.1);
                    border: 2px solid #e17055;
                    height: 160px;
                    position: relative;
                    transition: transform 0.3s ease;
                " onmouseover="this.style.transform='scale(1.05)'" onmouseout="this.style.transform='scale(1)'">
                    <h4 style="margin: 0 0 0.3rem 0; color: #2c3e50; font-size: 1rem; font-weight: bold;"><i class="bi bi-book-fill"></i> {purchase.get('book_name', 'Unknown')[:25]}{'...' if len(str(purchase.get('book_name', ''))) > 25 else ''}</h4>
                    <p style="margin: 0.2rem 0; color: #2c3e50; font-size: 0.8rem;"><i class="bi bi-person-badge-fill"></i> {purchase.get('supplier_name', 'Unknown')[:20]}</p>
                    <p style="margin: 0.2rem 0; color: #2c3e50; font-size: 0.8rem;"><i class="bi bi-calendar-fill"></i> {purchase.get('purchase_date', 'N/A')}</p>
                    <div style="position: absolute; bottom: 8px; left: 8px; right: 8px;">
                        <div style="background: rgba(255,255,255,0.3); padding: 0.5rem; border-radius: 8px; text-align: center;">
                            <div style="color: #2c3e50; font-weight: bold; font-size: 1rem;">₹{purchase.get('total_amount', 0):,.0f}</div>
                            <div style="color: #2c3e50; font-size: 0.75rem;">Qty: {purchase.get('quantity', 0)} @ ₹{purchase.get('price_per_unit', 0):,.0f}</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.info("📝 No purchase records found. Record your first purchase!")

# RECORD PURCHASE
elif action == "add":
    st.markdown('<div class="step-box"><h3>➕ Recording New Purchase</h3>Select a book and enter purchase details</div>', unsafe_allow_html=True)
    
    if not books:
        st.warning("⚠️ No books available. Please add books first.")
        if st.button("📚 Add Books", use_container_width=True):
            st.switch_page("pages/3_📚_Books_SIMPLE.py")
        st.stop()
    
    # Book Selection with Search
    st.markdown("#### Step 1: Select Book to Purchase")
    book_search = st.text_input("🔍 Search books:", placeholder="Type book name, author, or ISBN...")
    
    if book_search:
        search_lower = book_search.lower()
        filtered_books = [
            book for book in books
            if search_lower in book.get('name', '').lower()
            or search_lower in book.get('author', '').lower()
            or search_lower in book.get('isbn', '').lower()
        ]
    else:
        filtered_books = books
    
    if not filtered_books:
        st.info("No books match your search.")
    else:
        # Display books in grid for selection
        st.markdown("**Choose a book:**")
        cols = st.columns(3)
        selected_book = None
        
        for i, book in enumerate(filtered_books[:9]):  # Show max 9 books
            with cols[i % 3]:
                colors = get_category_color(book.get('category', 'Other'))
                if st.button(f"📖 {book['name'][:25]}{'...' if len(book['name']) > 25 else ''}", 
                           key=f"book_{book['id']}", use_container_width=True):
                    selected_book = book
        
        if selected_book:
            st.success(f"✅ Selected: **{selected_book['name']}**")
            
            # Purchase Form
            st.markdown("#### Step 2: Enter Purchase Details")
            with st.form("purchase_form"):
                col1, col2 = st.columns(2)
                
                with col1:
                    supplier_name = st.text_input("🏪 Supplier Name", placeholder="Enter supplier/vendor name")
                    quantity = st.number_input("📦 Quantity", min_value=1, value=1, step=1)
                    purchase_date = st.date_input("📅 Purchase Date", value=date.today())
                
                with col2:
                    price_per_unit = st.number_input("💰 Price per Unit (₹)", min_value=0.01, value=1.0, step=0.01)
                    total_amount = quantity * price_per_unit
                    st.metric("💵 Total Amount", f"₹{total_amount:,.2f}")
                
                notes = st.text_area("📝 Notes", placeholder="Additional notes about this purchase")
                
                if st.form_submit_button("✨ RECORD PURCHASE", use_container_width=True):
                    purchase_data = {
                        'company_id': company_id,
                        'book_id': selected_book['id'],
                        'supplier_name': supplier_name.strip(),
                        'quantity': quantity,
                        'price_per_unit': price_per_unit,
                        'total_amount': total_amount,
                        'purchase_date': purchase_date,
                        'notes': notes.strip()
                    }
                    
                    if db.add_purchase(purchase_data):
                        show_success(f"✅ Purchase recorded successfully! Stock updated for '{selected_book['name']}'")
                        st.balloons()
                        st.rerun()
                    else:
                        show_error("Failed to record purchase. Please try again.")

# PURCHASE ANALYTICS
elif action == "analytics":
    st.markdown('<div class="step-box"><h3>📊 Purchase Analytics</h3>View your purchase statistics and trends</div>', unsafe_allow_html=True)
    
    if purchases:
        # Summary metrics
        total_purchases = len(purchases)
        total_amount = sum(purchase['total_amount'] for purchase in purchases)
        total_quantity = sum(purchase['quantity'] for purchase in purchases)
        unique_books = len(set(purchase['book_id'] for purchase in purchases))
        unique_suppliers = len(set(purchase.get('supplier_name', 'Unknown') for purchase in purchases if purchase.get('supplier_name')))
        
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            st.metric("🛒 Total Purchases", total_purchases)
        with col2:
            st.metric("💰 Total Amount", f"₹{total_amount:,.0f}")
        with col3:
            st.metric("📦 Total Quantity", total_quantity)
        with col4:
            st.metric("📚 Unique Books", unique_books)
        with col5:
            st.metric("🏪 Suppliers", unique_suppliers)
        
        # Recent purchases
        st.markdown("#### 📋 Recent Purchases")
        recent_purchases = sorted(purchases, key=lambda x: x.get('purchase_date', ''), reverse=True)[:5]
        
        for purchase in recent_purchases:
            st.markdown(f"""
            <div style="background: #f8f9fa; padding: 1rem; border-radius: 10px; margin: 0.5rem 0; border-left: 4px solid #28a745;">
                <div style="display: flex; justify-content: space-between;">
                    <div>
                        <strong>📖 {purchase['book_name']}</strong> from <strong>{purchase.get('supplier_name', 'Unknown')}</strong>
                    </div>
                    <div>
                        <strong>₹{purchase['total_amount']}</strong> ({purchase['quantity']} units)
                    </div>
                </div>
                <small style="color: #6c757d;">{purchase.get('purchase_date', 'N/A')}</small>
            </div>
            """, unsafe_allow_html=True)
        
        # Top suppliers
        st.markdown("#### 🏪 Top Suppliers")
        supplier_data = {}
        for purchase in purchases:
            supplier = purchase.get('supplier_name', 'Unknown')
            if supplier not in supplier_data:
                supplier_data[supplier] = {'amount': 0, 'count': 0}
            supplier_data[supplier]['amount'] += purchase['total_amount']
            supplier_data[supplier]['count'] += 1
        
        sorted_suppliers = sorted(supplier_data.items(), key=lambda x: x[1]['amount'], reverse=True)[:5]
        
        for supplier, data in sorted_suppliers:
            st.markdown(f"""
            <div style="background: #e3f2fd; padding: 0.8rem; border-radius: 8px; margin: 0.3rem 0;">
                <div style="display: flex; justify-content: space-between;">
                    <strong>{supplier}</strong>
                    <span>₹{data['amount']:,.0f} ({data['count']} purchases)</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No purchase data available for analytics.")

# Quick Stats
if purchases:
    st.markdown("---")
    st.markdown("### 📊 Quick Stats")
    
    # Today's purchases
    today_purchases = [p for p in purchases if str(p.get('purchase_date')) == str(date.today())]
    today_amount = sum(p['total_amount'] for p in today_purchases)
    
    # This month's purchases
    current_month = date.today().strftime('%Y-%m')
    month_purchases = [p for p in purchases if str(p.get('purchase_date', '')).startswith(current_month)]
    month_amount = sum(p['total_amount'] for p in month_purchases)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("📅 Today's Purchases", len(today_purchases))
    with col2:
        st.metric("💰 Today's Amount", f"₹{today_amount:,.0f}")
    with col3:
        st.metric("📊 This Month", f"₹{month_amount:,.0f}")