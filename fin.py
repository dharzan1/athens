import pymysql
import tabulate

conn = pymysql.connect(host='localhost', user='root', password='password', db='athens',)
cursor = conn.cursor()

logged_user_id = None
logged_role = None
logged_username = None

def close_db():
    conn.close()

def register():
    global logged_user_id, logged_role, logged_username
    username = input("Username: ")
    password = input("Password: ")
    try:
        cursor.execute("INSERT INTO users (username, password,is_admin) VALUES (%s, %s,0)", (username, password, ))
        conn.commit()
        print("Registered!")
    except:
        print("Error: Username exists.")

def login():
    global logged_user_id, logged_role, logged_username
    username = input("Username: ")
    password = input("Password: ")
    cursor.execute("SELECT user_id, username, is_admin FROM users WHERE username = %s AND password = %s", (username, password))
    user = cursor.fetchone()
    if user:
        logged_user_id = user[0]
        logged_role = user[2]
        logged_username = user[1]
        print("Logged in as ",username)
        return True
    print("Invalid login.")
    return False

def view_products():
    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()
    header=['PRODUCT ID','NAME','PRICE','STOCK']    
    print(tabulate.tabulate(products,header,tablefmt='pipe',colalign=('left','center','center','right')))

def add_to_cart():
    pid = int(input("Product ID: "))
    qty=int(input('Enter quantity: '))
    cursor.execute("INSERT INTO cart (user_id, product_id, quantity) VALUES (%s, %s, %s)", (logged_user_id, pid,qty))
    conn.commit()
    print('Added to  cart')

def view_cart():
    cursor.execute("SELECT c.product_id, p.name, c.quantity, p.price FROM cart c JOIN products p ON c.product_id = p.product_id WHERE c.user_id = %s", (logged_user_id))
    items = cursor.fetchall()
    total = 0
    if items:
        for item in items:
            sub = item[2] * item[3]
            total += sub
            print(f"{item[1]}: Qty {item[2]}, ${item[3]}, Sub: ${sub}")
        print(f"Total: ${total}")
    else:
        print("Cart empty.")

def place_order():
    cursor.execute("SELECT c.product_id, p.name, c.quantity, p.price FROM cart c JOIN products p ON c.product_id = p.product_id WHERE c.user_id = %s", (logged_user_id,))
    items = cursor.fetchall()
    if not items:
        print("Cart empty.")
        return
    total = sum(item[2] * item[3] for item in items)
    cursor.execute("INSERT INTO orders (user_id) VALUES (%s)", (logged_user_id))
    order_id = cursor.lastrowid
    for item in items:
        cursor.execute("INSERT INTO order_items (order_id, product_id, quantity) VALUES (%s, %s, %s)", (order_id, item[0], item[2]))
    cursor.execute("DELETE FROM cart WHERE user_id = %s", (logged_user_id,))
    conn.commit()
    print(f"Order {order_id} placed. Total: ${total}")
    cursor.execute("SELECT order_date FROM orders WHERE order_id = %s", (order_id))
    date = cursor.fetchone()[0]
    bill = f"Order {order_id}\n:User  {logged_username}\nDate: {date}\n"
    for item in items:
        sub = item[2] * item[3]
        bill += f"{item[1]}: {item[2]} x ${item[3]} = ${sub}\n"
    bill += f"Total: ${total}\nThanks!"
    with open(f"bill_{order_id}.txt", "w") as f:
        f.write(bill)
    print(f"Bill saved: bill_{order_id}.txt")

def user_menu():
    while True:
        print("\nUser  Menu: 1.View Products 2.Add to Cart 3.View Cart 4.Place Order 5.Logout")
        ch = input("Choice: ")
        if ch == '1':
            view_products()
        elif ch == '2':
            add_to_cart()
        elif ch == '3':
            view_cart()
        elif ch == '4':
            place_order()
        elif ch == '5':
            logout()
            return
        else:
            print("Invalid.")

def admin_add_product():
    view_products()
    name = input("Name: ")
    price = int(input("Price: "))
    qty = int(input("Qty: "))
    cursor.execute("INSERT INTO products (name,price, quantity) VALUES (%s, %s, %s)", (name,price, qty))
    conn.commit()
    print("Added.")

def admin_edit_product():
    view_products()
    pid = int(input("ID to edit: "))
    name = input("New name: ")
    desc = input("New desc: ")
    price = float(input("New price: "))
    qty = int(input("New qty: "))
    cursor.execute("UPDATE products SET name=%, price=%s, quantity=%s WHERE product_id=%s", (name,price, qty, pid))
    conn.commit()
    print("Updated.")

def admin_delete_product():
    view_products()
    pid = int(input("ID to delete: "))
    cursor.execute("DELETE FROM products WHERE product_id = %s", (pid))
    conn.commit()
    print("Deleted.")

def admin_view_orders():
    cursor.execute("SELECT o.order_id, u.username, o.order_date FROM orders o JOIN users u ON o.user_id = u.user_id")
    orders = cursor.fetchall()
    for o in orders:
        print(o)


def admin_menu():
    while True:
        print("\nAdmin Menu: \n1.Add Product \n2.Edit Product \n3.Delete Product \n4.View Orders \n5.Logout")
        ch = input("Choice: ")
        if ch == '1':
            admin_add_product()
        elif ch == '2':
            admin_edit_product()
        elif ch == '3':
            admin_delete_product()
        elif ch == '4':
            admin_view_orders()
        elif ch == '5':
            logout()
            return
        else:
            print("Invalid.")

def logout():
    global logged_user_id, logged_role, logged_username
    logged_user_id = None
    logged_role = None
    logged_username = None
    print("Logged out.")

    
print('='*128)
print('='*128)
print("                                                                                 ATHENS: The Spirit of Champions")
print('='*128)
print('='*128)


while True:
    if logged_user_id:
        if logged_role == 0:
            user_menu()
        else:
            admin_menu()
    else:
        print("\nMain Menu : \n1.Register \n2.Login \n3.Exit")
        ch = input("Choice: ")
        if ch == '1':
            register()
        elif ch == '2':
            if login():
                continue
        elif ch == '3':
            close_db()
            break
        else:
            print("Invalid.")
