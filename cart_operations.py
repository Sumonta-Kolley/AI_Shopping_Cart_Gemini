# cart_operations.py
# =========================================================
# SHOPPING CART BUSINESS LOGIC (lists and functions only)
# =========================================================
# Each cart item is a nested list:
#   [Product ID, Product Name, Price, Quantity]
# Example:
#   cart = [[101, "Laptop Bag", 1200.0, 2], [102, "Mouse", 650.0, 1]]


# 1. ADD PRODUCT
def add_product(cart, product_id, name, price, quantity):
    if product_id <= 0:
        return "Invalid product ID"
    if name.strip() == "":
        return "Product name cannot be empty"
    if price <= 0 or quantity <= 0:
        return "Price and quantity must be positive"

    for item in cart:
        if item[0] == product_id:
            item[3] = item[3] + quantity
            return "Existing product quantity updated"

    cart.append([product_id, name.strip(), price, quantity])
    return "Product added successfully"


# 2. VIEW ALL PRODUCTS (returns a formatted table)
def view_cart(cart):
    if len(cart) == 0:
        return "Shopping cart is empty"

    lines = []
    lines.append("========== SHOPPING CART ==========")
    lines.append(f"{'ID':<8}{'PRODUCT':<20}{'PRICE':>10}{'QTY':>6}{'AMOUNT':>12}")
    for item in cart:
        amount = item[2] * item[3]
        lines.append(
            f"{item[0]:<8}{item[1]:<20}{item[2]:>10.2f}{item[3]:>6}{amount:>12.2f}"
        )
    lines.append("===================================")
    return "\n".join(lines)


# 3. SEARCH PRODUCT BY ID (returns the item or None)
def search_product(cart, product_id):
    for item in cart:
        if item[0] == product_id:
            return item
    return None


# 4. SEARCH PRODUCT BY NAME (returns a list of matches)
def search_product_by_name(cart, name):
    matches = []
    for item in cart:
        if name.lower() in item[1].lower():
            matches.append(item)
    return matches


# 5. UPDATE PRODUCT QUANTITY
def update_quantity(cart, product_id, quantity):
    if quantity <= 0:
        return "Quantity must be greater than zero"
    for item in cart:
        if item[0] == product_id:
            item[3] = quantity
            return "Quantity updated successfully"
    return "Product not found"


# 6. UPDATE PRODUCT PRICE
def update_price(cart, product_id, price):
    if price <= 0:
        return "Price must be positive"
    for item in cart:
        if item[0] == product_id:
            item[2] = price
            return "Price updated successfully"
    return "Product not found"


# 7. DELETE PRODUCT BY ID
def delete_product(cart, product_id):
    for item in cart:
        if item[0] == product_id:
            cart.remove(item)
            return "Product removed successfully"
    return "Product not found"


# 8. CLEAR CART
def clear_cart(cart):
    cart.clear()
    return "Shopping cart cleared"


# 9. CALCULATE SUBTOTAL
def calculate_subtotal(cart):
    total = 0
    for item in cart:
        total = total + (item[2] * item[3])
    return total


# 10. COUNT UNIQUE PRODUCTS
def count_products(cart):
    return len(cart)


# 11. COUNT TOTAL ITEMS (sum of quantities)
def count_total_quantity(cart):
    total = 0
    for item in cart:
        total = total + item[3]
    return total


# 12. FIND MOST EXPENSIVE PRODUCT (returns the item or None)
def find_expensive_product(cart):
    if len(cart) == 0:
        return None
    expensive = cart[0]
    for item in cart:
        if item[2] > expensive[2]:
            expensive = item
    return expensive


# 13. FIND CHEAPEST PRODUCT (returns the item or None)
def find_cheapest_product(cart):
    if len(cart) == 0:
        return None
    cheapest = cart[0]
    for item in cart:
        if item[2] < cheapest[2]:
            cheapest = item
    return cheapest


# 14. SORT PRODUCTS BY PRICE
def sort_by_price(cart):
    cart.sort(key=lambda item: item[2])
    return "Cart sorted by price"


# 15. SORT PRODUCTS BY NAME
def sort_by_name(cart):
    cart.sort(key=lambda item: item[1].lower())
    return "Cart sorted by name"


# 16. REVERSE CART
def reverse_cart(cart):
    cart.reverse()
    return "Cart reversed"


# 17. CALCULATE DISCOUNT FROM A PERCENTAGE
def calculate_discount(cart, discount_percentage):
    subtotal = calculate_subtotal(cart)
    return subtotal * discount_percentage / 100


# 18. APPLY COUPON (returns discount amount and a message)
def apply_coupon(cart, coupon_code):
    subtotal = calculate_subtotal(cart)
    code = coupon_code.strip().upper()

    if code == "SAVE10":
        if subtotal >= 1000:
            return subtotal * 10 / 100, "10% coupon applied"
        return 0, "SAVE10 needs a minimum purchase of Rs. 1000"

    if code == "SAVE20":
        if subtotal >= 5000:
            return subtotal * 20 / 100, "20% coupon applied"
        return 0, "SAVE20 needs a minimum purchase of Rs. 5000"

    return 0, "Invalid coupon code"


# 19a. CALCULATE BILL VALUES
# Returns a list: [subtotal, discount, tax, final_amount]
def calculate_bill(cart, discount=0, tax_percentage=5):
    subtotal = calculate_subtotal(cart)
    taxable_amount = subtotal - discount
    tax = taxable_amount * tax_percentage / 100
    final_amount = taxable_amount + tax
    return [round(subtotal, 2), round(discount, 2), round(tax, 2), round(final_amount, 2)]


# 19b. GENERATE FINAL BILL TEXT
def generate_bill(cart, discount=0, tax_percentage=5):
    if len(cart) == 0:
        return "Cart is empty"
    if discount < 0 or discount > calculate_subtotal(cart):
        return "Invalid discount"

    subtotal, discount, tax, final_amount = calculate_bill(cart, discount, tax_percentage)
    lines = [
        "\n========== FINAL BILL ==========",
        f"Subtotal:      Rs. {subtotal:.2f}",
        f"Discount:    - Rs. {discount:.2f}",
        f"Tax ({tax_percentage}%):      Rs. {tax:.2f}",
        f"Final Amount:  Rs. {final_amount:.2f}",
        "================================",
    ]
    return "\n".join(lines)


# 20. CART SUMMARY TEXT
def cart_summary(cart):
    lines = [
        "\n========== CART SUMMARY ==========",
        f"Unique products: {count_products(cart)}",
        f"Total item quantity: {count_total_quantity(cart)}",
        f"Subtotal: Rs. {calculate_subtotal(cart):.2f}",
        "=================================",
    ]
    return "\n".join(lines)


# 21. COPY CART (creates a separate copy of every item)
def copy_cart(cart):
    new_cart = []
    for item in cart:
        new_cart.append(item.copy())
    return new_cart


# 22. PRODUCTS ABOVE A PRICE (returns a list)
def products_above_price(cart, minimum_price):
    matches = []
    for item in cart:
        if item[2] > minimum_price:
            matches.append(item)
    return matches


# 23. PRODUCTS BELOW A PRICE (returns a list)
def products_below_price(cart, maximum_price):
    matches = []
    for item in cart:
        if item[2] < maximum_price:
            matches.append(item)
    return matches


# 24. PRODUCTS WITH LOW QUANTITY (returns a list)
def low_quantity_products(cart, limit=2):
    matches = []
    for item in cart:
        if item[3] <= limit:
            matches.append(item)
    return matches


# 25. AVERAGE PRODUCT PRICE
def average_product_price(cart):
    if len(cart) == 0:
        return 0
    total = 0
    for item in cart:
        total = total + item[2]
    return total / len(cart)


# 26. MERGE DUPLICATE PRODUCT ENTRIES
def remove_duplicate_products(cart):
    index = 0
    while index < len(cart):
        next_index = index + 1
        while next_index < len(cart):
            if cart[index][0] == cart[next_index][0]:
                cart[index][3] += cart[next_index][3]
                cart.pop(next_index)
            else:
                next_index += 1
        index += 1
    return "Duplicate product entries merged"


# 27. EXPORT CART AS TEXT (used by the reports and Gemini)
def export_cart_text(cart):
    if len(cart) == 0:
        return "Shopping cart is empty"

    report = "SHOPPING CART REPORT\n"
    report += "--------------------\n"
    for item in cart:
        amount = item[2] * item[3]
        report += (
            f"Product: {item[1]} | Price: {item[2]} | "
            f"Quantity: {item[3]} | Amount: {amount}\n"
        )
    report += f"Subtotal: {calculate_subtotal(cart)}"
    return report