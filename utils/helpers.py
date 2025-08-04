import streamlit as st
from datetime import datetime, date
import pandas as pd
from typing import List, Dict, Any, Optional

def init_session_state():
    """Initialize session state variables"""
    if 'selected_company' not in st.session_state:
        st.session_state.selected_company = None
    if 'cart_items' not in st.session_state:
        st.session_state.cart_items = []
    if 'invoice_counter' not in st.session_state:
        st.session_state.invoice_counter = 1

def format_currency(amount: float) -> str:
    """Format amount as currency"""
    return f"₹{amount:,.2f}"

def format_date(date_obj) -> str:
    """Format date for display"""
    if isinstance(date_obj, str):
        return date_obj
    elif isinstance(date_obj, (date, datetime)):
        return date_obj.strftime("%d/%m/%Y")
    return str(date_obj)

def validate_email(email: str) -> bool:
    """Basic email validation"""
    return '@' in email and '.' in email.split('@')[1]

def validate_phone(phone: str) -> bool:
    """Basic phone validation"""
    clean_phone = phone.replace(' ', '').replace('-', '').replace('+', '')
    return clean_phone.isdigit() and len(clean_phone) >= 10

def show_success(message: str):
    """Show success message"""
    st.success(f"✅ {message}")

def show_error(message: str):
    """Show error message"""
    st.error(f"❌ {message}")

def show_warning(message: str):
    """Show warning message"""
    st.warning(f"⚠️ {message}")

def show_info(message: str):
    """Show info message"""
    st.info(f"ℹ️ {message}")

def create_download_link(file_path: str, file_name: str = ""):
    """Create download link for file"""
    if not file_name:
        file_name = file_path.split('/')[-1]
    
    try:
        with open(file_path, 'rb') as f:
            file_data = f.read()
        
        st.download_button(
            label=f"📥 Download {file_name}",
            data=file_data,
            file_name=file_name,
            mime='application/pdf'
        )
        return True
    except Exception as e:
        st.error(f"Error creating download link: {e}")
        return False

def paginate_data(data: List[Dict], page_size: int = 10):
    """Paginate data for display"""
    if not data:
        return [], 0, 0
    
    total_pages = len(data) // page_size + (1 if len(data) % page_size > 0 else 0)
    
    if 'current_page' not in st.session_state:
        st.session_state.current_page = 1
    
    # Pagination controls
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        if st.button("⬅️ Previous") and st.session_state.current_page > 1:
            st.session_state.current_page -= 1
            st.rerun()
    
    with col2:
        st.write(f"Page {st.session_state.current_page} of {total_pages}")
    
    with col3:
        if st.button("Next ➡️") and st.session_state.current_page < total_pages:
            st.session_state.current_page += 1
            st.rerun()
    
    # Get data for current page
    start_idx = (st.session_state.current_page - 1) * page_size
    end_idx = start_idx + page_size
    page_data = data[start_idx:end_idx]
    
    return page_data, st.session_state.current_page, total_pages

def get_category_color(category: str) -> Dict[str, str]:
    """Get modern color scheme for book category"""
    category_colors = {
        'fiction': {'bg': 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', 'accent': '#667eea', 'text': '#ffffff'},
        'non-fiction': {'bg': 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)', 'accent': '#f093fb', 'text': '#ffffff'},
        'educational': {'bg': 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)', 'accent': '#4facfe', 'text': '#ffffff'},
        'religious': {'bg': 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)', 'accent': '#43e97b', 'text': '#ffffff'},
        'biography': {'bg': 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)', 'accent': '#fa709a', 'text': '#ffffff'},
        'history': {'bg': 'linear-gradient(135deg, #a8edea 0%, #fed6e3 100%)', 'accent': '#a8edea', 'text': '#2c3e50'},
        'science': {'bg': 'linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%)', 'accent': '#fcb69f', 'text': '#2c3e50'},
        'children': {'bg': 'linear-gradient(135deg, #fbc2eb 0%, #a6c1ee 100%)', 'accent': '#fbc2eb', 'text': '#2c3e50'},
        'poetry': {'bg': 'linear-gradient(135deg, #84fab0 0%, #8fd3f4 100%)', 'accent': '#84fab0', 'text': '#2c3e50'},
        'philosophy': {'bg': 'linear-gradient(135deg, #cfd9df 0%, #e2ebf0 100%)', 'accent': '#cfd9df', 'text': '#2c3e50'},
        'other': {'bg': 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', 'accent': '#667eea', 'text': '#ffffff'}
    }
    
    category_key = category.lower().strip() if category else 'other'
    return category_colors.get(category_key, category_colors['other'])

def create_modern_book_card(book: Dict[str, Any], show_actions: bool = False) -> str:
    """Create modern book card HTML"""
    # Clean and validate book data
    name = str(book.get('name', 'Unknown Book')).strip() or 'Unknown Book'
    author = str(book.get('author') or '').strip() or 'Unknown Author'
    
    # Get actual category from book data
    category = str(book.get('category') or 'Other').strip()
    if not category or category == 'None':
        category = 'Other'
    
    isbn = str(book.get('isbn', '')).strip() or 'No ISBN'
    
    try:
        stock = int(book.get('stock_quantity', 0) or 0)
        price = float(book.get('selling_price', 0) or 0)
    except (ValueError, TypeError):
        stock = 0
        price = 0.0
    
    colors = get_category_color(category)
    
    # Stock status
    if stock > 10:
        stock_status = f'<span style="color: #4caf50; font-weight: bold;">✅ In Stock ({stock})</span>'
    elif stock > 0:
        stock_status = f'<span style="color: #ff9800; font-weight: bold;">⚠️ Low Stock ({stock})</span>'
    else:
        stock_status = '<span style="color: #f44336; font-weight: bold;">❌ Out of Stock</span>'
    
    card_html = f"""
    <div style="
        background: {colors['bg']};
        border-radius: 20px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
        border: 1px solid rgba(255,255,255,0.2);
    " class="modern-book-card">
        
        <!-- Category Badge -->
        <div style="
            position: absolute;
            top: 15px;
            right: 15px;
            background: rgba(255,255,255,0.2);
            color: {colors['text']};
            padding: 0.3rem 0.8rem;
            border-radius: 20px;
            font-size: 0.8rem;
            font-weight: bold;
            backdrop-filter: blur(10px);
">{category.title()}</div>
        
        <!-- Main Content -->
        <div style="margin-top: 1rem;">
            <h3 style="
                color: {colors['text']};
                margin: 0 0 0.5rem 0;
                font-size: 1.4rem;
                font-weight: bold;
                line-height: 1.3;
            ">📖 {name}</h3>
            
            <p style="
                color: {colors['text']};
                margin: 0 0 1rem 0;
                font-size: 1rem;
                opacity: 0.9;
">✍️ {author}</p>
            
            <!-- Info Grid -->
            <div style="
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 1rem;
                margin: 1rem 0;
            ">
                <div>
                    <div style="color: {colors['text']}; font-size: 0.9rem; opacity: 0.8;">ISBN</div>
                    <div style="
                        color: {colors['text']};
                        font-weight: bold;
                        background: rgba(255,255,255,0.2);
                        padding: 0.3rem 0.6rem;
                        border-radius: 8px;
                        font-family: monospace;
                        margin-top: 0.2rem;
                    ">{isbn}</div>
                </div>
                <div>
                    <div style="color: {colors['text']}; font-size: 0.9rem; opacity: 0.8;">Price</div>
                    <div style="
                        color: {colors['text']};
                        font-weight: bold;
                        font-size: 1.2rem;
                        margin-top: 0.2rem;
                    ">₹{price:,.0f}</div>
                </div>
            </div>
            
            <!-- Stock Status -->
            <div style="
                background: rgba(255,255,255,0.2);
                padding: 0.8rem;
                border-radius: 12px;
                margin-top: 1rem;
                backdrop-filter: blur(10px);
            ">
                {stock_status}
            </div>
        </div>
    </div>
    """
    
    return card_html

def filter_data(data: List[Dict], search_term: str, search_fields: List[str]) -> List[Dict]:
    """Filter data based on search term"""
    if not search_term:
        return data
    
    search_term = search_term.lower()
    filtered_data = []
    
    for item in data:
        for field in search_fields:
            if field in item and search_term in str(item[field]).lower():
                filtered_data.append(item)
                break
    
    return filtered_data

def filter_by_isbn(data: List[Dict], isbn_term: str) -> List[Dict]:
    """Filter data specifically by ISBN"""
    if not isbn_term:
        return data
    
    isbn_term = isbn_term.lower().strip()
    return [item for item in data if isbn_term in str(item.get('isbn', '')).lower()]

def export_to_csv(data: List[Dict], filename: str = "") -> bytes:
    """Export data to CSV"""
    if not filename:
        filename = f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    
    df = pd.DataFrame(data)
    return df.to_csv(index=False).encode('utf-8')

def calculate_stock_value(books: List[Dict]) -> Dict[str, float]:
    """Calculate total stock value"""
    total_purchase_value = 0
    total_selling_value = 0
    total_profit = 0
    
    for book in books:
        available_stock = book['stock_quantity'] - book.get('damaged_quantity', 0) - book.get('lost_quantity', 0)
        purchase_value = available_stock * book.get('purchase_price', 0)
        selling_value = available_stock * book.get('selling_price', 0)
        
        total_purchase_value += purchase_value
        total_selling_value += selling_value
        total_profit += (selling_value - purchase_value)
    
    return {
        'total_purchase_value': total_purchase_value,
        'total_selling_value': total_selling_value,
        'total_profit': total_profit
    }

def get_low_stock_books(books: List[Dict], threshold: int = 5) -> List[Dict]:
    """Get books with low stock"""
    low_stock_books = []
    
    for book in books:
        available_stock = book['stock_quantity'] - book.get('damaged_quantity', 0) - book.get('lost_quantity', 0)
        if available_stock <= threshold:
            low_stock_books.append({
                **book,
                'available_stock': available_stock
            })
    
    return low_stock_books

def create_filter_ui(books: List[Dict]) -> Dict[str, Any]:
    """Create comprehensive filter UI for books"""
    col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
    
    with col1:
        search_term = st.text_input("🔍 Search books...", placeholder="Enter book name, author, category")
    
    with col2:
        isbn_filter = st.text_input("📖 ISBN Filter", placeholder="Enter ISBN")
    
    with col3:
        language_options = ["All"] + list(set(book.get('language', 'English') for book in books))
        language_filter = st.selectbox("Language", language_options)
    
    with col4:
        category_options = ["All"] + list(set(book.get('category', 'Uncategorized') for book in books))
        category_filter = st.selectbox("Category", category_options)
    
    return {
        'search_term': search_term,
        'isbn_filter': isbn_filter,
        'language_filter': language_filter,
        'category_filter': category_filter
    }

def apply_book_filters(books: List[Dict], filters: Dict[str, Any]) -> List[Dict]:
    """Apply all filters to book list"""
    filtered_books = books
    
    # Apply search filter
    if filters['search_term']:
        filtered_books = filter_data(filtered_books, filters['search_term'], ['name', 'author', 'category'])
    
    # Apply ISBN filter
    if filters['isbn_filter']:
        filtered_books = filter_by_isbn(filtered_books, filters['isbn_filter'])
    
    # Apply language filter
    if filters['language_filter'] != "All":
        filtered_books = [book for book in filtered_books if book.get('language', 'English') == filters['language_filter']]
    
    # Apply category filter
    if filters['category_filter'] != "All":
        filtered_books = [book for book in filtered_books if book.get('category', 'Uncategorized') == filters['category_filter']]
    
    return filtered_books

def searchable_selectbox(label: str, options: List[str], key: str = "", placeholder: str = "Type to search...") -> Optional[str]:
    """Create a searchable selectbox with filtering"""
    if not options:
        st.warning(f"No options available for {label}")
        return None
    
    # Create search input
    search_key = f"{key}_search" if key else f"{label.lower().replace(' ', '_')}_search"
    search_term = st.text_input(f"🔍 Search {label}", placeholder=placeholder, key=search_key)
    
    # Filter options based on search
    if search_term:
        filtered_options = [opt for opt in options if search_term.lower() in opt.lower()]
        if not filtered_options:
            st.warning(f"No {label.lower()} found matching '{search_term}'")
            return None
    else:
        filtered_options = options
    
    # Show selectbox with filtered options
    if filtered_options:
        return st.selectbox(f"Select {label}", filtered_options, key=key if key else None)
    
    return None

def searchable_multiselect(label: str, options: List[str], default: List[str] = [], key: str = "", placeholder: str = "Type to search...") -> List[str]:
    """Create a searchable multiselect with filtering"""
    if not options:
        st.warning(f"No options available for {label}")
        return []
    
    # Create search input
    search_key = f"{key}_search" if key else f"{label.lower().replace(' ', '_')}_search"
    search_term = st.text_input(f"🔍 Search {label}", placeholder=placeholder, key=search_key)
    
    # Filter options based on search
    if search_term:
        filtered_options = [opt for opt in options if search_term.lower() in opt.lower()]
    else:
        filtered_options = options
    
    # Show multiselect with filtered options
    if filtered_options:
        return st.multiselect(f"Select {label}", filtered_options, default=default, key=key if key else None)
    
    return []

def generate_dashboard_metrics(db):
    """Generate metrics for dashboard"""
    try:
        # Total companies
        companies = db.get_all_companies()
        total_companies = len(companies)
        
        # Total books
        books = db.get_all_books()
        total_books = len(books)
        
        # Total customers
        customers = db.get_all_customers()
        total_customers = len(customers)
        
        # Total sales
        all_sales = []
        for company in companies:
            sales = db.get_sales_by_company(company['id'])
            all_sales.extend(sales)
        
        total_sales = len(all_sales)
        total_revenue = sum(sale['final_amount'] for sale in all_sales)
        
        # Stock value
        stock_metrics = calculate_stock_value(books)
        
        # Low stock items
        low_stock_items = get_low_stock_books(books)
        
        return {
            'total_companies': total_companies,
            'total_books': total_books,
            'total_customers': total_customers,
            'total_sales': total_sales,
            'total_revenue': total_revenue,
            'stock_value': stock_metrics['total_selling_value'],
            'low_stock_count': len(low_stock_items),
            'low_stock_items': low_stock_items
        }
    
    except Exception as e:
        st.error(f"Error generating dashboard metrics: {e}")
        return {}
