import streamlit as st
import pandas as pd
from datetime import datetime, date
import sys, os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db_manager import DatabaseManager
from utils.helpers import show_success, show_error, format_currency, create_modern_book_card, get_category_color

st.set_page_config(page_title="💰 Sales", page_icon="💰", layout="wide")

# Premium CSS
st.markdown("""
<style>
.stButton > button {
    background: linear-gradient(90deg, rgb(255, 230, 0) 0%, rgb(255, 145, 0) 60%, rgb(255, 0, 0) 100%) !important;
    color: #8B0000 !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.75rem 2rem !important;
    font-size: 1.1rem !important;
    font-weight: bold !important;
    box-shadow: 0 4px 15px rgba(255, 145, 0, 0.4) !important;
    transition: all 0.3s ease !important;
    text-transform: uppercase !important;
    letter-spacing: 1px !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 20px rgba(255, 145, 0, 0.6) !important;
}
.help-box {background: #e8f5e8; padding: 1rem; border-radius: 8px; margin: 1rem 0; border-left: 4px solid #4caf50;}
.step-box {background: #fff3e0; padding: 1rem; border-radius: 8px; margin: 1rem 0; border-left: 4px solid #ff9800;}
.cart-item {background: #f5f5f5; padding: 1rem; border-radius: 8px; margin: 0.5rem 0; border-left: 4px solid #2196f3;}
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def get_database():
    conn_str = "postgresql://neondb_owner:npg_R81aBEUPvtMC@ep-fragrant-tooth-a1j6h75o-pooler.ap-southeast-1.aws.neon.tech/neondb?sslmode=require"
    return DatabaseManager(conn_str)

db = get_database()

# Initialize cart
if 'cart' not in st.session_state:
    st.session_state.cart = []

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

# Compact Header
st.markdown('<h2 style="margin: 0; padding: 0.5rem 0; color: #2c3e50;">💰 Sales Management</h2>', unsafe_allow_html=True)

# Get companies
companies = db.get_all_companies()
if not companies:
    st.error("❌ No companies found!")
    st.stop()

# Compact Company Selection
company_names = [comp['name'] for comp in companies]
if len(companies) == 1:
    selected_company_name = company_names[0]
    st.markdown(f'<div style="background: #e8f5e8; padding: 0.5rem; border-radius: 5px; margin: 0.5rem 0; font-size: 0.9rem;"><strong>Company:</strong> {selected_company_name}</div>', unsafe_allow_html=True)
else:
    selected_company_name = st.selectbox("Company:", company_names)

selected_company = next(comp for comp in companies if comp['name'] == selected_company_name)
company_id = selected_company['id']

# Get books and customers
books = db.get_books_by_company(company_id)
customers = db.get_customers_by_company(company_id)

# Filter available books (with stock)
available_books = [book for book in books if book.get('stock_quantity', 0) > 0]

if not available_books:
    st.error("❌ No books with stock available!")
    if st.button("📚 Add Books", use_container_width=True):
        st.switch_page("pages/3_📚_Books.py")
    st.stop()

# Compact Action Selection
col1, col2 = st.columns(2)
with col1:
    if st.button("🛒 New Sale", use_container_width=True):
        st.session_state.action = "sale"
with col2:
    if st.button("📋 History", use_container_width=True):
        st.session_state.action = "history"

if 'action' not in st.session_state:
    st.session_state.action = "sale"

action = st.session_state.action

# MAKE SALE
if action == "sale":
    st.markdown('<div class="step-box">🛒 <strong>Making a Sale</strong> - Add books to cart and complete sale</div>', unsafe_allow_html=True)
    
    # Split Step 3 and 4 into left-right layout
    col_left, col_right = st.columns([1, 1])
    
    # Step 3: Customer Selection (Left Side)
    with col_left:
        st.markdown('<div style="background: #e3f2fd; padding: 0.8rem; border-radius: 8px; margin: 0.5rem 0; border-left: 3px solid #2196f3;"><strong>👥 Customer</strong></div>', unsafe_allow_html=True)
        
        # Customer search with permanent add button
        col_search, col_add = st.columns([3, 1])
        
        with col_search:
            customer_search = st.text_input("🔍 Search customers:", placeholder="Type customer name or phone...")
        
        with col_add:
            st.markdown("<br>", unsafe_allow_html=True)  # Add spacing
            if st.button("➕ Add New", help="Add new customer"):
                st.session_state.show_add_form = True
        
        if customer_search:
            search_lower = customer_search.lower()
            filtered_customers = [
                customer for customer in customers
                if search_lower in customer.get('name', '').lower()
                or search_lower in customer.get('phone', '').lower()
            ]
        else:
            filtered_customers = customers
        
        if not filtered_customers and customer_search:
            st.info(f"🔍 No customers found for '{customer_search}'")
        
        # Show add customer form if button clicked
        if st.session_state.get('show_add_form', False):
            with st.form("quick_add_customer"):
                st.markdown("**✨ Quick Add Customer:**")
                new_name = st.text_input("👤 Customer Name *", value=customer_search if customer_search else "")
                new_phone = st.text_input("📞 Phone Number")
                new_email = st.text_input("📧 Email Address")
                
                col_submit, col_cancel = st.columns(2)
                with col_submit:
                    submitted = st.form_submit_button("✨ ADD CUSTOMER")
                with col_cancel:
                    cancelled = st.form_submit_button("❌ CANCEL")
                
                if submitted:
                    if new_name.strip():
                        from models.customer import Customer
                        customer = Customer(
                            company_id=company_id,
                            name=new_name.strip(),
                            phone=new_phone.strip(),
                            email=new_email.strip(),
                            address='',
                            gst_no=''
                        )
                        if db.add_customer(customer.to_dict()):
                            show_success(f"✅ Customer '{new_name}' added successfully!")
                            st.session_state.show_add_form = False
                            st.rerun()
                        else:
                            show_error("Failed to add customer")
                    else:
                        show_error("Customer name is required!")
                
                if cancelled:
                    st.session_state.show_add_form = False
                    st.rerun()
        
        customer_options = ["Walk-in Customer (No record)"] + [f"{cust['name']} - {cust.get('phone', 'No phone')}" for cust in filtered_customers]
        selected_customer = st.selectbox("Who is buying?", customer_options)
        
        if selected_customer == "Walk-in Customer (No record)":
            customer_id = None
            st.info("💡 This sale won't be linked to any customer")
        else:
            customer_id = filtered_customers[customer_options.index(selected_customer) - 1]['id']
            st.success(f"✅ Customer: {selected_customer}")
    
    # Step 4: Add Books to Cart (Right Side)
    with col_right:
        st.markdown('<div style="background: #f3e5f5; padding: 0.8rem; border-radius: 8px; margin: 0.5rem 0; border-left: 3px solid #9c27b0;"><strong>📚 Books</strong></div>', unsafe_allow_html=True)
    
        # Enhanced filters for book selection
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            book_search = st.text_input("🔍 Search books:", placeholder="Type book name, author, or ISBN...")
        
        with col2:
            categories = list(set([book.get('category', 'Other') for book in available_books if book.get('category')]))
            categories = ['All'] + sorted(categories)
            category_filter = st.selectbox("📚 Category:", categories)
        
        with col3:
            languages = list(set([book.get('language', 'Other') for book in available_books if book.get('language')]))
            languages = ['All'] + sorted(languages)
            language_filter = st.selectbox("🌍 Language:", languages)
        
        # Apply filters
        filtered_books = available_books
        
        if book_search:
            search_lower = book_search.lower()
            filtered_books = [
                book for book in filtered_books
                if search_lower in book.get('name', '').lower()
                or search_lower in book.get('author', '').lower()
                or search_lower in book.get('isbn', '').lower()
            ]
        
        if category_filter != 'All':
            filtered_books = [book for book in filtered_books if book.get('category') == category_filter]
        
        if language_filter != 'All':
            filtered_books = [book for book in filtered_books if book.get('language') == language_filter]
        
        st.write(f"📊 Found **{len(filtered_books)}** books")
    
    # Book selection dropdown only
    if filtered_books:
        book_options = [f"{book['name']} - ₹{book.get('selling_price', 0)} (Stock: {book.get('stock_quantity', 0)})" for book in filtered_books]
        selected_book_name = st.selectbox("Select book:", book_options)
        selected_book = filtered_books[book_options.index(selected_book_name)] if selected_book_name else None
    else:
        selected_book = None
        st.info("No books match your search criteria.")
    
    if selected_book:
        col1, col2 = st.columns(2)
    
        with col1:
            max_qty = selected_book.get('stock_quantity', 0)
            quantity = st.number_input("Quantity:", min_value=1, max_value=max_qty, value=1)
        
        with col2:
            price = st.number_input("Price per book:", value=max(float(selected_book.get('selling_price', 0)), 0.01), min_value=0.01)
    
        if st.button("🛒 ADD TO SHOPPING CART", use_container_width=True, type="primary"):
            st.markdown("""
            <style>
            .stButton > button {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border: none;
                border-radius: 12px;
                padding: 0.75rem 2rem;
                font-size: 1.1rem;
                font-weight: bold;
                box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
                transition: all 0.3s ease;
            }
            .stButton > button:hover {
                transform: translateY(-2px);
                box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
            }
            </style>
            """, unsafe_allow_html=True)
            # Check if book already in cart
            existing_item = next((item for item in st.session_state.cart if item['book_id'] == selected_book['id']), None)
            
            if existing_item:
                existing_item['quantity'] += quantity
                existing_item['total'] = existing_item['quantity'] * existing_item['price']
                show_success(f"Updated {selected_book['name']} quantity in cart")
            else:
                cart_item = {
                    'book_id': selected_book['id'],
                    'name': selected_book['name'],
                    'quantity': quantity,
                    'price': price,
                    'total': quantity * price,
                    'max_stock': max_qty
                }
                st.session_state.cart.append(cart_item)
                show_success(f"Added {selected_book['name']} to cart")
            
            st.rerun()
    
    # Display Cart
    if st.session_state.cart:
        st.markdown("#### 🛒 Your Cart")
        
        total_amount = 0
        for i, item in enumerate(st.session_state.cart):
            col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
            
            with col1:
                st.write(f"📖 **{item['name']}**")
            with col2:
                st.write(f"Qty: {item['quantity']}")
            with col3:
                st.write(f"₹{item['total']}")
            with col4:
                if st.button("🗑️", key=f"remove_{i}", help="Remove from cart"):
                    st.session_state.cart.pop(i)
                    st.rerun()
            
            total_amount += item['total']
        
        st.markdown("---")
        st.markdown(f"### 💰 Total: ₹{total_amount}")
        
        # Complete Sale
        col1, col2 = st.columns(2)
        with col1:
            payment_status = st.selectbox("Payment Status:", ["Completed", "Pending"])
        with col2:
            discount = st.number_input("Discount (₹):", min_value=0.0, value=0.0)
        
        final_amount = total_amount - discount
        st.markdown(f"### 🎯 Final Amount: ₹{final_amount}")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ COMPLETE SALE", use_container_width=True, type="primary"):
                # Generate invoice number
                invoice_no = db.generate_invoice_number(company_id)
                
                # Prepare sale data
                sale_data = {
                    'company_id': company_id,
                    'customer_id': customer_id,
                    'invoice_no': invoice_no,
                    'sale_date': date.today().isoformat(),
                    'total_amount': total_amount,
                    'discount': discount,
                    'tax_amount': 0,
                    'final_amount': final_amount,
                    'payment_status': payment_status,
                    'notes': ''
                }
                
                # Prepare sale items
                sale_items = []
                for item in st.session_state.cart:
                    sale_items.append({
                        'book_id': item['book_id'],
                        'quantity': item['quantity'],
                        'price_per_unit': item['price'],
                        'total_price': item['total']
                    })
                
                # Save sale
                if db.add_sale(sale_data, sale_items):
                    show_success(f"✅ Sale completed! Invoice: {invoice_no}")
                    st.session_state.completed_sale_id = invoice_no
                    st.balloons()
                    st.session_state.cart = []  # Clear cart
                    st.rerun()
                else:
                    show_error("Failed to complete sale. Please try again.")
        
        with col2:
            # Show invoice button if sale is completed
            if st.session_state.get('completed_sale_id'):
                if st.button("📄 VIEW INVOICE", use_container_width=True):
                    invoice_no = st.session_state.completed_sale_id
                    invoice_url = f"http://127.0.0.1:5001/invoice.html?invoice_id={invoice_no}"
                    st.markdown(f'<meta http-equiv="refresh" content="0; url={invoice_url}" />', unsafe_allow_html=True)
                    del st.session_state.completed_sale_id
    
    else:
        st.info("🛒 Cart is empty. Add some books to make a sale!")
    
    # Clear Cart Button
    if st.session_state.cart:
        if st.button("🗑️ CLEAR CART", use_container_width=True):
            st.session_state.cart = []
            st.rerun()

# VIEW HISTORY
elif action == "history":
    st.markdown('<div class="step-box">📋 <strong>Sales History</strong> - View all your sales</div>', unsafe_allow_html=True)
    
    # Get sales for this company
    sales = db.get_sales_by_company(company_id)
    
    if sales:
        st.write(f"📊 Found **{len(sales)}** sales records")
        
        # Simple search
        search = st.text_input("🔍 Search sales:", placeholder="Type invoice number or customer name...")
        
        if search:
            search_lower = search.lower()
            filtered_sales = [
                sale for sale in sales
                if search_lower in sale.get('invoice_no', '').lower()
                or search_lower in sale.get('customer_name', '').lower()
            ]
        else:
            filtered_sales = sales
        
        # Display sales
        for sale in filtered_sales:
            status_color = "🟢" if sale.get('payment_status') == 'Completed' else "🟡"
            
            with st.expander(f"{status_color} {sale['invoice_no']} - ₹{sale['final_amount']} ({sale.get('customer_name', 'Walk-in')})"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Date:** {sale.get('sale_date', 'N/A')}")
                    st.write(f"**Customer:** {sale.get('customer_name', 'Walk-in Customer')}")
                    st.write(f"**Payment:** {status_color} {sale.get('payment_status', 'N/A')}")
                
                with col2:
                    st.write(f"**Total:** ₹{sale.get('total_amount', 0)}")
                    st.write(f"**Discount:** ₹{sale.get('discount', 0)}")
                    st.write(f"**Final:** ₹{sale.get('final_amount', 0)}")
                
                # Get sale items
                sale_details = db.get_sale_details(sale['id'])
                if sale_details['items']:
                    st.markdown("**Items sold:**")
                    for item in sale_details['items']:
                        st.write(f"• {item['book_name']} × {item['quantity']} = ₹{item['total_price']}")
                
                # Invoice button for each sale
                if st.button(f"📄 View Invoice", key=f"invoice_{sale['id']}"):
                    invoice_url = f"http://127.0.0.1:5001/invoice.html?invoice_id={sale['invoice_no']}"
                    st.markdown(f'<meta http-equiv="refresh" content="0; url={invoice_url}" />', unsafe_allow_html=True)
    
    else:
        st.info("📝 No sales recorded yet. Make your first sale!")

# Quick Stats
if action == "sale":
    st.markdown("---")
    st.markdown("### 📊 Today's Quick Stats")
    
    # Get today's sales
    today_sales = [sale for sale in db.get_sales_by_company(company_id) 
                   if sale.get('sale_date') == str(date.today())]
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("📊 Today's Sales", len(today_sales))
    with col2:
        today_revenue = sum(sale.get('final_amount', 0) for sale in today_sales)
        st.metric("💰 Today's Revenue", f"₹{today_revenue}")
    with col3:
        available_stock = sum(book.get('stock_quantity', 0) for book in available_books)
        st.metric("📦 Available Stock", available_stock)