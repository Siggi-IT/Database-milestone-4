import pymysql
from sshtunnel import SSHTunnelForwarder
import getpass

# ht26_2_1dl305_group_33
ssh_username = input("Enter your SSH username: ")
ssh_password = getpass.getpass("Enter your SSH password: ")
db_user = input("Enter your group name: ")
db_password = getpass.getpass("Enter your group password: ")

tunnel = SSHTunnelForwarder(
    ('fries.it.uu.se', 22),
    ssh_username=ssh_username,
    ssh_password=ssh_password,
    remote_bind_address=('127.0.0.1', 3306)
)
tunnel.start()

mydb = pymysql.connect(
    host='127.0.0.1',
    user=db_user,
    password=db_password,
    port=tunnel.local_bind_port,
    db=db_user
)

# Excute MySQL statements
mycursor = mydb.cursor()

product_id = input("Enter the Product ID: ")
mycursor.execute(
    "SELECT ProductID, Title, Discount FROM Product WHERE ProductID = %s",
    (product_id,)
)
product = mycursor.fetchone()

if product is None:
    print("Product not found")

else:
    print(f"Product: {product[1]} (ID: {product[0]})")
    print(f"Current discount: {product[2]}%")


    choose = input("<-- Want to change the discount? (Y/N):").strip().lower()
    if choose == 'y' :
        new_discount = int(input("Enter new discount percentage: "))
        mycursor.execute("UPDATE Product SET Discount = %s WHERE ProductID = %s", 
            (new_discount, product_id))
        mydb.commit()
        print(f"Discount updated for product {new_discount}%")

# Close MySQL and SSH connections
mydb.close()
tunnel.stop()


