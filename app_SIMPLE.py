import streamlit as st
import sys
import os

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.db_manager import DatabaseManager

st.set_page_config(
    page_title="📚 Book Inventory System",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Simple CSS for better UX
st.markdown("""
<style>
.main-header {
    background: linear-gradient(90deg, #4CAF50 0%, #45a049 100%);
    padding: 2rem;
    border-radius: 10px;
    color: white;
    text-align: center;
    margin-bottom: 2rem;
}
.welcome-box {
    background: #e8f5e8;
    padding: 1.5rem;
    border-radius: 10px;
    border-left: 5px solid #4CAF50;
    margin: 1rem 0;
}
.feature-box {
    background: #f0f8ff;
    padding: 1rem;
    border-radius: 8px;
    border-left: 4px solid #2196F3;
    margin: 0.5rem 0;
}
.big-button {
    font-size: 1.2rem !important;
    padding: 1rem 2rem !important;
    margin: 0.5rem 0 !important;
}
</style>
""", unsafe_allow_html=True)

# Initialize database
@st.cache_resource
def get_database():
    conn_str = "postgresql://neondb_owner:npg_R81aBEUPvtMC@ep-fragrant-tooth-a1j6h75o-pooler.ap-southeast-1.aws.neon.tech/neondb?sslmode=require"
    return DatabaseManager(conn_str)

db = get_database()

# Create tables if they don't exist
try:
    db.create_tables()
except Exception as e:
    st.error(f"Database connection error: {e}")

# Main Header
st.markdown("""
<div class="main-header">
    <h1>📚 Book Inventory Management System</h1>
    <h3>प्रान्तीय युवा प्रकोष्ठ - सुल्तानपुर</h3>
    <p>Simple • Easy • Effective</p>
</div>
""", unsafe_allow_html=True)

# Welcome Message
st.markdown("""
<div class="welcome-box">
    <h2>🎉 Welcome to Your Book Management System!</h2>
    <p><strong>This system helps you:</strong></p>
    <ul>
        <li>📚 Manage your book inventory</li>
        <li>💰 Track sales and purchases</li>
        <li>👥 Manage customers and companies</li>
        <li>📊 View reports and analytics</li>
    </ul>
    <p><strong>👆 Use the sidebar menu to navigate between different sections.</strong></p>
</div>
""", unsafe_allow_html=True)

# Quick Start Guide
st.markdown("## 🚀 Quick Start Guide")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    <div class="feature-box">
        <h4>🏢 Step 1: Add Your Company</h4>
        <p>Start by adding your company details. This is required before you can add books or make sales.</p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("🏢 Add Company", use_container_width=True):
        st.switch_page("pages/2_🏢_Companies.py")

with col2:
    st.markdown("""
    <div class="feature-box">
        <h4>📚 Step 2: Add Your Books</h4>
        <p>Add all your books to the inventory with details like name, author, price, and stock quantity.</p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("📚 Manage Books", use_container_width=True):
        st.switch_page("pages/3_📚_Books_SIMPLE.py")

st.markdown("---")

col3, col4 = st.columns(2)

with col3:
    st.markdown("""
    <div class="feature-box">
        <h4>👥 Step 3: Add Customers (Optional)</h4>
        <p>Add customer details to track who buys your books. You can also make sales without customer details.</p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("👥 Manage Customers", use_container_width=True):
        st.switch_page("pages/4_👥_Customers_SIMPLE.py")

with col4:
    st.markdown("""
    <div class="feature-box">
        <h4>💰 Step 4: Start Selling</h4>
        <p>Make sales by adding books to cart and completing transactions. Track all your sales easily.</p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("💰 Make Sales", use_container_width=True):
        st.switch_page("pages/6_💰_Sales_SIMPLE.py")

# System Status
st.markdown("---")
st.markdown("## 📊 System Status")

try:
    companies = db.get_all_companies()
    books = db.get_all_books()
    customers = db.get_all_customers()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("🏢 Companies", len(companies))
    with col2:
        st.metric("📚 Books", len(books))
    with col3:
        st.metric("👥 Customers", len(customers))
    with col4:
        total_stock = sum(book.get('stock_quantity', 0) for book in books)
        st.metric("📦 Total Stock", total_stock)
    
    # Quick recommendations
    if len(companies) == 0:
        st.warning("⚠️ Start by adding your company details!")
    elif len(books) == 0:
        st.warning("⚠️ Add some books to your inventory!")
    else:
        st.success("✅ System is ready! You can start making sales.")

except Exception as e:
    st.error(f"Error checking system status: {e}")

# Help Section
st.markdown("---")
st.markdown("## ❓ Need Help?")

with st.expander("📖 How to use this system"):
    st.markdown("""
    **Getting Started:**
    1. **Add Company** - Go to Companies page and add your business details
    2. **Add Books** - Go to Books page and add your inventory
    3. **Add Customers** - (Optional) Add customer details for tracking
    4. **Make Sales** - Use the Sales page to sell books and track transactions
    
    **Tips:**
    - Use the search boxes to quickly find books or customers
    - You can make sales without adding customer details (walk-in sales)
    - Check the Dashboard for quick overview of your business
    - Use Reports page to analyze your sales performance
    """)

with st.expander("🔧 Common Issues"):
    st.markdown("""
    **Problem: Can't add books**
    - Solution: Make sure you have added at least one company first
    
    **Problem: Can't make sales**
    - Solution: Ensure you have books with stock quantity > 0
    
    **Problem: Search not working**
    - Solution: Try typing the exact name or use partial words
    
    **Problem: Data not saving**
    - Solution: Check your internet connection and try again
    """)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 1rem;">
    <p>📚 Book Inventory Management System | Made Simple for Everyone</p>
    <p>प्रान्तीय युवा प्रकोष्ठ - सुल्तानपुर</p>
</div>
""", unsafe_allow_html=True)