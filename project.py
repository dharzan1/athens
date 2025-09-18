import pymysql as mys
mycon=mys.connect(host='localhost',user='root',password='password',database='athens')
c=mycon.cursor()

def register(is_admin):
    username=input('Enter username ')
    password=input('Enter password ')
    try:
        c.execute('insert into users (username,password,is_admin) values (%s,%s,%s)',(username,password,is_admin))
        mycon.commit()
        print('Registration successful')
    except mys.IntegrityError:
        print('Username already exist. ')

def login():
    username=input('Username ')
    password=input('Password ')
    c.execute('select user_id , is_admin from users where username = %s and password=%s',(username,password))
    out=c.fetchone
    if out:
        print('Welcome ',username)
        return out
    else:
        print('Invalid Credentials')
        return None

def admin_menu():
    while True:
        print('ADMIN MENU')
        print("1. View all orders")
        print("2. Update product stock and price")
        print("3. Add new product")
        print("4. place order")
        print('5.logout')
        choice = input("Choose:")
        if choice == '1':
                      c.execute('SELECT o.order_id, u.username, o.order_date FROM orders o JOIN users u ON o.user_id = u.user_id ORDER BY o.order_date DESC')
                      orders=c.fetchall()
                      for order_id,username,order_date in orders:
                                      print('Order Id ',order_id,' User ',username,' Date ',order_date)
                                      c.execute('SELECT p.name, oi.quantity, oi.price FROM order_items oi JOIN products p ON oi.product_id = p.product_idWHERE oi.order_id = %s', (order_id,))
                                      items=c.fetchall()
                                      for name,qty,price in items:
                                                print(name,' Qty: ',qty,'Price: ',price)

        elif choice == '2':
            pid = input("Enter product ID to add to cart: ")
            qty = int(input("Quantity: "))
            c.execute("SELECT stock FROM products WHERE product_id=%s", (pid))
            stock = c.fetchone()
            if not stock or stock[0] < qty:
                print("Not enough stock.")
                continue
            
            c.execute("SELECT quantity FROM carts WHERE user_id=%s AND product_id=%s", (user_id, pid))
            existing = c.fetchone()
            if existing:
                new_qty = existing[0] + qty
                c.execute("UPDATE carts SET quantity=%s WHERE user_id=%s AND product_id=%s", (new_qty, user_id, pid))
            else:
                c.execute("INSERT INTO carts (user_id, product_id, quantity) VALUES (%s, %s, %s)", (user_id, pid, qty))
            mys.commit()
            print("Added to cart.")
            
        elif choice == "3":
            c.execute("""
                SELECT p.name, c.quantity, p.price
                FROM carts c JOIN products p ON c.product_id = p.product_id
                WHERE c.user_id = %s
            """, (user_id,))
            items = c.fetchall()
            if not items:
                print("Cart is empty.")
            else:
                for name, qty, price in items:
                    print(f"{name} - Qty: {qty}, Price each: {price}")
        elif choice == "4":
            # Place order
            c.execute("SELECT product_id, quantity FROM carts WHERE user_id=%s", (user_id,))
            cart_items = c.fetchall()
            if not cart_items:
                print("Cart is empty.")
                continue
            # Check stock again
            stock_ok = True
            for pid, qty in cart_items:
                c.execute("SELECT stock FROM products WHERE product_id=%s", (pid,))
                stock = c.fetchone()[0]
                if stock < qty:
                    print(f"Not enough stock for product ID {pid}.")
                    stock_ok = False
                    break
            if not stock_ok:
                continue
            # Create order
            c.execute("INSERT INTO orders (user_id) VALUES (%s)", (user_id,))
            order_id = c.lastrowid
            for pid, qty in cart_items:
                c.execute("SELECT price FROM products WHERE product_id=%s", (pid,))
                price = c.fetchone()[0]
                c.execute("INSERT INTO order_items (order_id, product_id, quantity, price) VALUES (%s, %s, %s, %s)",
                               (order_id, pid, qty, price))
                c.execute("UPDATE products SET stock = stock - %s WHERE product_id=%s", (qty, pid))
            c.execute("DELETE FROM carts WHERE user_id=%s", (user_id,))
            mys.commit()
            print(f"Order {order_id} placed successfully.")
        elif choice == "5":
            break
        else:
            print("Invalid choice.")
                        
                                
                      

register()

