# cart_dashboard.py
# Menu-driven command-line interface.
# It calls the functions in cart_operations.py.

from cart_operations import (
    add_product,
    view_cart,
    search_product,
    search_product_by_name,
    update_quantity,
    update_price,
    delete_product,
    clear_cart,
    calculate_subtotal,
    count_products,
    count_total_quantity,
    find_expensive_product,
    find_cheapest_product,
    sort_by_price,
    sort_by_name,
    reverse_cart,
    cart_summary,
    products_above_price,
    products_below_price,
    low_quantity_products,
    average_product_price,
    remove_duplicate_products,
    export_cart_text,
    apply_coupon,
    generate_bill,
)


# ----------------------------------
# INPUT HELPERS (prevent crashes)
# ----------------------------------
def read_int(message):
    while True:
        try:
            return int(input(message))
        except ValueError:
            print("Please enter a whole number.")


def read_float(message):
    while True:
        try:
            return float(input(message))
        except ValueError:
            print("Please enter a valid number.")


# ----------------------------------
# DISPLAY HELPERS
# ----------------------------------
def format_item(item):
    return (
        f"ID: {item[0]} | Name: {item[1]} | "
        f"Price: Rs. {item[2]:.2f} | Quantity: {item[3]}"
    )


def print_items(items, empty_message):
    if len(items) == 0:
        print(empty_message)
        return
    for item in items:
        print(format_item(item))


def print_menu():
    print("\n====================================")
    print("       SHOPPING CART DASHBOARD")
    print("====================================")
    print("1. Add Product")
    print("2. View Cart")
    print("3. Search Product By ID")
    print("4. Search Product By Name")
    print("5. Update Quantity")
    print("6. Update Price")
    print("7. Delete Product")
    print("8. Clear Cart")
    print("9. Calculate Subtotal")
    print("10. Generate Bill")
    print("11. Apply Coupon")
    print("12. Count Products")
    print("13. Find Expensive Product")
    print("14. Find Cheapest Product")
    print("15. Sort By Price")
    print("16. Sort By Name")
    print("17. Reverse Cart")
    print("18. Cart Summary")
    print("19. Products Above Price")
    print("20. Products Below Price")
    print("21. Low Quantity Products")
    print("22. Average Product Price")
    print("23. Merge Duplicate Products")
    print("24. Export Cart Report")
    print("25. Exit")


# ----------------------------------
# MAIN DASHBOARD LOOP
# ----------------------------------
def shopping_dashboard():
    cart = []

    while True:
        print_menu()
        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            product_id = read_int("Enter product ID: ")
            name = input("Enter product name: ")
            price = read_float("Enter price: ")
            quantity = read_int("Enter quantity: ")
            print(add_product(cart, product_id, name, price, quantity))

        elif choice == "2":
            print(view_cart(cart))

        elif choice == "3":
            product_id = read_int("Enter product ID: ")
            item = search_product(cart, product_id)
            if item is None:
                print("Product not found")
            else:
                print("Product found")
                print(format_item(item))

        elif choice == "4":
            name = input("Enter product name: ")
            print_items(search_product_by_name(cart, name), "No matching product found")

        elif choice == "5":
            product_id = read_int("Enter product ID: ")
            quantity = read_int("Enter new quantity: ")
            print(update_quantity(cart, product_id, quantity))

        elif choice == "6":
            product_id = read_int("Enter product ID: ")
            price = read_float("Enter new price: ")
            print(update_price(cart, product_id, price))

        elif choice == "7":
            product_id = read_int("Enter product ID: ")
            print(delete_product(cart, product_id))

        elif choice == "8":
            confirm = input("Are you sure you want to clear the cart? (y/n): ").lower()
            if confirm == "y":
                print(clear_cart(cart))
            else:
                print("Clear cancelled")

        elif choice == "9":
            print(f"Subtotal: Rs. {calculate_subtotal(cart):.2f}")

        elif choice == "10":
            print(generate_bill(cart))

        elif choice == "11":
            coupon = input("Enter coupon code: ")
            discount, message = apply_coupon(cart, coupon)
            print(message)
            print(generate_bill(cart, discount))

        elif choice == "12":
            print("Unique products:", count_products(cart))
            print("Total quantities:", count_total_quantity(cart))

        elif choice == "13":
            expensive = find_expensive_product(cart)
            if expensive is None:
                print("Cart is empty")
            else:
                print("Most expensive product:", expensive[1])
                print("Price:", expensive[2])

        elif choice == "14":
            cheapest = find_cheapest_product(cart)
            if cheapest is None:
                print("Cart is empty")
            else:
                print("Cheapest product:", cheapest[1])
                print("Price:", cheapest[2])

        elif choice == "15":
            print(sort_by_price(cart))
            print(view_cart(cart))

        elif choice == "16":
            print(sort_by_name(cart))
            print(view_cart(cart))

        elif choice == "17":
            print(reverse_cart(cart))
            print(view_cart(cart))

        elif choice == "18":
            print(cart_summary(cart))

        elif choice == "19":
            price = read_float("Enter minimum price: ")
            print_items(products_above_price(cart, price), "No products found")

        elif choice == "20":
            price = read_float("Enter maximum price: ")
            print_items(products_below_price(cart, price), "No products found")

        elif choice == "21":
            print_items(low_quantity_products(cart), "No low quantity products")

        elif choice == "22":
            print(f"Average price: Rs. {average_product_price(cart):.2f}")

        elif choice == "23":
            print(remove_duplicate_products(cart))

        elif choice == "24":
            print(export_cart_text(cart))

        elif choice == "25":
            print("Thank you for shopping!")
            break

        else:
            print("Invalid choice. Try again.")