import streamlit as st
import pandas as pd
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db_manager import DatabaseManager
from models.book import Book
from utils.helpers import show_success, show_error, format_currency, get_category_color, create_modern_book_card

st.set_page_config(page_title="📚 Books", page_icon="📚", layout="wide")

# Simple CSS for better UX
st.markdown("""
<style>
.help-box {background: #e8f5e8; padding: 1rem; border-radius: 8px; margin: 1rem 0; border-left: 4px solid #4caf50;}
.step-box {background: #fff3e0; padding: 1rem; border-radius: 8px; margin: 1rem 0; border-left: 4px solid #ff9800;}
.big-button {font-size: 1.3rem !important; padding: 1rem 2rem !important; margin: 1rem 0 !important;}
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
st.title("📚 Book Management - Made Simple!")
st.markdown('<div class="help-box">🎯 <strong>What can you do here?</strong><br>• View all your books<br>• Add new books to inventory<br>• Edit existing books<br>• Update stock quantities</div>', unsafe_allow_html=True)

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
    selected_company_name = st.selectbox("Select your company:", company_names, help="Choose which company's books to manage")

selected_company = next(comp for comp in companies if comp['name'] == selected_company_name)
company_id = selected_company['id']

# Action Selection
st.markdown("### Step 2: What Do You Want To Do?")
col1, col2, col3, col4 = st.columns(4)

with col1:
    if st.button("👀 VIEW BOOKS", use_container_width=True, help="See all books"):
        st.session_state.action = "view"
with col2:
    if st.button("➕ ADD BOOK", use_container_width=True, help="Add new book"):
        st.session_state.action = "add"
with col3:
    if st.button("✏️ EDIT BOOK", use_container_width=True, help="Change book details"):
        st.session_state.action = "edit"
with col4:
    if st.button("📦 UPDATE STOCK", use_container_width=True, help="Change quantity"):
        st.session_state.action = "stock"

if 'action' not in st.session_state:
    st.session_state.action = "view"

action = st.session_state.action

# Get books for this company
books = db.get_books_by_company(company_id)

# VIEW BOOKS
if action == "view":
    st.markdown('<div class="step-box">📖 <strong>Viewing Books</strong> - Here are all your books</div>', unsafe_allow_html=True)
    
    if books:
        # Enhanced filters
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            search = st.text_input("🔍 Search books:", placeholder="Type book name, author, or ISBN...")
        
        with col2:
            categories = list(set([book.get('category', 'Other') for book in books if book.get('category')]))
            categories = ['All'] + sorted(categories)
            category_filter = st.selectbox("📚 Category:", categories)
        
        with col3:
            languages = list(set([book.get('language', 'Other') for book in books if book.get('language')]))
            languages = ['All'] + sorted(languages)
            language_filter = st.selectbox("🌍 Language:", languages)
        
        # Apply filters
        filtered_books = books
        
        if search:
            search_lower = search.lower()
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
        
        # Add modern card CSS
        st.markdown("""
        <style>
        .modern-book-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 20px 40px rgba(0,0,0,0.15);
        }
        </style>
        """, unsafe_allow_html=True)
        
        # Display books in 3-column grid
        cols = st.columns(3)
        for i, book in enumerate(filtered_books):
            with cols[i % 3]:
                colors = get_category_color(book.get('category', 'Other'))
                
                # Get purchase history for this book
                purchases = db.get_purchases_by_company(company_id)
                book_purchases = [p for p in purchases if p.get('book_id') == book['id']]
                last_purchase = max(book_purchases, key=lambda x: x.get('purchase_date', ''), default=None) if book_purchases else None
                
                st.markdown(f"""
                <div style="
                    background: {colors['bg']};
                    border-radius: 20px;
                    padding: 1.5rem;
                    margin: 0.5rem 0;
                    box-shadow: 0 8px 25px rgba(0,0,0,0.1);
                    border: 1px solid rgba(255,255,255,0.2);
                    transition: transform 0.3s ease;
                    height: 240px;
                    position: relative;
                " onmouseover="this.style.transform='translateY(-5px)'" onmouseout="this.style.transform='translateY(0)'">
                    <div style="position: absolute; top: 10px; right: 10px; background: rgba(255,255,255,0.3); padding: 0.3rem 0.6rem; border-radius: 15px; font-size: 0.7rem; color: {colors['text']};">{book.get('category', 'Other')}</div>
                    <h4 style="color: {colors['text']}; margin: 0 0 0.5rem 0; font-size: 1.1rem; line-height: 1.3;">📖 {book.get('name', 'Unknown')[:30]}{'...' if len(str(book.get('name', ''))) > 30 else ''}</h4>
                    <p style="color: {colors['text']}; margin: 0.3rem 0; opacity: 0.9; font-size: 0.9rem;">✍️ {book.get('author', 'Unknown')}</p>
                    <p style="color: #000; margin: 0.3rem 0; font-size: 0.8rem; font-family: monospace; background: linear-gradient(45deg, #FFD700, #FFA500); padding: 0.3rem 0.5rem; border-radius: 8px; display: inline-block; font-weight: bold; box-shadow: 0 2px 5px rgba(0,0,0,0.2); border: 1px solid rgba(255,255,255,0.3);">📖 ISBN: {book.get('isbn', 'N/A')}</p>
                    <p style="color: {colors['text']}; margin: 0.2rem 0; font-size: 0.75rem; opacity: 0.8;">📅 Last Purchase: {last_purchase.get('purchase_date', 'Never') if last_purchase else 'Never'}</p>
                    <div style="position: absolute; bottom: 15px; left: 15px; right: 15px;">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <span style="color: {colors['text']}; font-weight: bold; font-size: 1.1rem;">₹{book.get('selling_price', 0)}</span>
                            <span style="background: rgba(255,255,255,0.3); padding: 0.2rem 0.5rem; border-radius: 10px; color: {colors['text']}; font-size: 0.8rem;">Stock: {book.get('stock_quantity', 0)}</span>
                        </div>
                        <div style="text-align: center; margin-top: 0.3rem;">
                            <span style="color: {colors['text']}; font-size: 0.7rem; opacity: 0.8;">Purchases: {len(book_purchases)}</span>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.info("📝 No books found. Add your first book!")

# ADD BOOK
elif action == "add":
    st.markdown('<div class="step-box">➕ <strong>Adding New Book</strong> - Fill the form below</div>', unsafe_allow_html=True)
    
    with st.form("add_book"):
        st.markdown("#### 📝 Book Details")
        
        # Required field
        book_name = st.text_input("📚 Book Name *", placeholder="Enter book title (Required)")
        
        # Optional fields
        st.markdown("##### Optional Information:")
        col1, col2 = st.columns(2)
        
        with col1:
            author = st.text_input("✍️ Author", placeholder="Author name")
            # Get categories from view books filter
            categories = list(set([book.get('category', 'Other') for book in books if book.get('category')]))
            categories = ['All'] + sorted(categories)
            category = st.selectbox("📂 Category", [cat for cat in categories if cat != 'All'])
            language = st.selectbox("🌍 Language", ["Hindi", "English", "Other"])
        
        with col2:
            isbn = st.text_input("🔢 ISBN Code", placeholder="Book code")
            purchase_price = st.number_input("💰 Purchase Price (₹)", min_value=0.0, value=0.0, step=1.0)
            selling_price = st.number_input("💵 Selling Price (₹)", min_value=0.0, value=0.0, step=1.0)
            stock = st.number_input("📦 Stock Quantity", min_value=0, value=1, step=1)
        
        st.markdown("---")
        if st.form_submit_button("✨ ADD THIS BOOK TO INVENTORY", use_container_width=True):
            if not book_name.strip():
                show_error("Book name is required!")
            else:
                book = Book(
                    company_id=company_id,
                    name=book_name.strip(),
                    author=author.strip(),
                    category=category,
                    language=language,
                    isbn=isbn.strip(),
                    purchase_price=purchase_price,
                    selling_price=selling_price,
                    stock_quantity=stock
                )
                
                if db.add_book(book.to_dict()):
                    show_success(f"✅ Book '{book_name}' added successfully!")
                    st.balloons()
                    st.rerun()
                else:
                    show_error("Failed to add book. Please try again.")

# EDIT BOOK
elif action == "edit":
    st.markdown('<div class="step-box">✏️ <strong>Editing Book</strong> - Search and select book to edit</div>', unsafe_allow_html=True)
    
    if books:
        # Same filters as view books
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            edit_search = st.text_input("🔍 Search books:", placeholder="Type book name, author, or ISBN...")
        
        with col2:
            categories = list(set([book.get('category', 'Other') for book in books if book.get('category')]))
            categories = ['All'] + sorted(categories)
            edit_category_filter = st.selectbox("📚 Category:", categories)
        
        with col3:
            languages = list(set([book.get('language', 'Other') for book in books if book.get('language')]))
            languages = ['All'] + sorted(languages)
            edit_language_filter = st.selectbox("🌍 Language:", languages)
        
        # Apply same filters as view books
        filtered_books = books
        
        if edit_search:
            search_lower = edit_search.lower()
            filtered_books = [
                book for book in filtered_books
                if search_lower in book.get('name', '').lower()
                or search_lower in book.get('author', '').lower()
                or search_lower in book.get('isbn', '').lower()
            ]
        
        if edit_category_filter != 'All':
            filtered_books = [book for book in filtered_books if book.get('category') == edit_category_filter]
        
        if edit_language_filter != 'All':
            filtered_books = [book for book in filtered_books if book.get('language') == edit_language_filter]
        
        st.write(f"📊 Found **{len(filtered_books)}** books")
        
        if filtered_books:
            book_options = [f"{book['name']} - {book.get('author', 'Unknown')}" for book in filtered_books]
            selected_book_name = st.selectbox("📚 Select book to edit:", book_options)
            selected_book = filtered_books[book_options.index(selected_book_name)]
        
        if selected_book_name:
            selected_book = books[book_options.index(selected_book_name)]
            
            with st.form("edit_book"):
                st.markdown(f"#### Editing: {selected_book['name']}")
                
                book_name = st.text_input("📚 Book Name", value=selected_book['name'])
                
                col1, col2 = st.columns(2)
                with col1:
                    author = st.text_input("✍️ Author", value=selected_book.get('author', ''))
                    # Get categories from database
                    categories = list(set([book.get('category', 'Other') for book in books if book.get('category')]))
                    categories = sorted(categories)
                    current_category = selected_book.get('category', 'Other')
                    if current_category not in categories:
                        categories.append(current_category)
                    category = st.selectbox("📂 Category", categories, index=categories.index(current_category))
                    language = st.selectbox("🌍 Language", 
                        ["Hindi", "English", "Other"],
                        index=["Hindi", "English", "Other"].index(selected_book.get('language', 'Hindi')))
                
                with col2:
                    isbn = st.text_input("🔢 ISBN", value=selected_book.get('isbn', ''))
                    purchase_price = st.number_input("💰 Purchase Price", value=float(selected_book.get('purchase_price', 0)))
                    selling_price = st.number_input("💵 Selling Price", value=float(selected_book.get('selling_price', 0)))
                    stock = st.number_input("📦 Stock", value=int(selected_book.get('stock_quantity', 0)))
                
                st.markdown("---")
                if st.form_submit_button("💾 UPDATE BOOK", use_container_width=True):
                    updated_book = Book(
                        id=selected_book['id'],
                        company_id=company_id,
                        name=book_name.strip(),
                        author=author.strip(),
                        category=category,
                        language=language,
                        isbn=isbn.strip(),
                        purchase_price=purchase_price,
                        selling_price=selling_price,
                        stock_quantity=stock
                    )
                    
                    if db.update_book(selected_book['id'], updated_book.to_dict()):
                        show_success("✅ Book updated successfully!")
                        st.rerun()
                    else:
                        show_error("Failed to update book.")
    else:
        st.info("No books to edit. Add some books first!")

# UPDATE STOCK
elif action == "stock":
    st.markdown('<div class="step-box">📦 <strong>Update Stock</strong> - Change book quantities</div>', unsafe_allow_html=True)
    
    if books:
        # Enhanced filters for stock update
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            stock_search = st.text_input("🔍 Search books for stock update:", placeholder="Type book name, author, or ISBN...")
        
        with col2:
            categories = list(set([book.get('category', 'Other') for book in books if book.get('category')]))
            categories = ['All'] + sorted(categories)
            stock_category_filter = st.selectbox("📚 Category:", categories)
        
        with col3:
            languages = list(set([book.get('language', 'Other') for book in books if book.get('language')]))
            languages = ['All'] + sorted(languages)
            stock_language_filter = st.selectbox("🌍 Language:", languages)
        
        # Apply filters
        filtered_books = books
        
        if stock_search:
            search_lower = stock_search.lower()
            filtered_books = [
                book for book in filtered_books
                if search_lower in book.get('name', '').lower()
                or search_lower in book.get('author', '').lower()
                or search_lower in book.get('isbn', '').lower()
            ]
        
        if stock_category_filter != 'All':
            filtered_books = [book for book in filtered_books if book.get('category') == stock_category_filter]
        
        if stock_language_filter != 'All':
            filtered_books = [book for book in filtered_books if book.get('language') == stock_language_filter]
        
        st.write(f"📊 Found **{len(filtered_books)}** books")
        
        if filtered_books:
            book_options = [f"{book['name']} (Current: {book.get('stock_quantity', 0)})" for book in filtered_books]
            selected_book_name = st.selectbox("📚 Select book:", book_options)
            selected_book = filtered_books[book_options.index(selected_book_name)]
        
        if selected_book_name:
            selected_book = books[book_options.index(selected_book_name)]
            
            st.markdown(f"#### Current Stock: {selected_book.get('stock_quantity', 0)} books")
            
            col1, col2 = st.columns(2)
            with col1:
                action_type = st.radio("What do you want to do?", 
                    ["➕ Add more books", "➖ Remove books", "🔄 Set exact quantity"])
            
            with col2:
                if action_type == "🔄 Set exact quantity":
                    new_quantity = st.number_input("New total quantity:", min_value=0, value=selected_book.get('stock_quantity', 0))
                else:
                    change_quantity = st.number_input("How many books?", min_value=1, value=1)
            
            if st.button("📦 UPDATE STOCK", use_container_width=True):
                current_stock = selected_book.get('stock_quantity', 0)
                
                if action_type == "➕ Add more books":
                    new_stock = current_stock + change_quantity
                elif action_type == "➖ Remove books":
                    new_stock = max(0, current_stock - change_quantity)
                else:  # Set exact quantity
                    new_stock = new_quantity
                
                # Update in database
                updated_book = selected_book.copy()
                updated_book['stock_quantity'] = new_stock
                
                if db.update_book(selected_book['id'], updated_book):
                    show_success(f"✅ Stock updated! {current_stock} → {new_stock}")
                    st.rerun()
                else:
                    show_error("Failed to update stock.")
    else:
        st.info("No books to update. Add some books first!")

# Quick Stats
if books:
    st.markdown("---")
    st.markdown("### 📊 Quick Stats")
    col1, col2, col3, col4 = st.columns(4)
    
    total_books = len(books)
    total_stock = sum(book.get('stock_quantity', 0) for book in books)
    total_value = sum(book.get('stock_quantity', 0) * book.get('selling_price', 0) for book in books)
    avg_price = total_value / total_stock if total_stock > 0 else 0
    categories = len(set(book.get('category', 'Other') for book in books))
    
    with col1:
        st.metric("📚 Total Books", total_books)
    with col2:
        st.metric("📦 Total Stock", total_stock)
    with col3:
        st.metric("💰 Stock Value", f"₹{total_value:,.0f}")
    with col4:
        st.metric("💵 Avg Price", f"₹{avg_price:,.0f}")