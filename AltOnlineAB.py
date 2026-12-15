import pymysql
from sshtunnel import SSHTunnelForwarder
import getpass

# ht26_2_1dl305_group_33
# Get SSH username and password (Studium username and password)
ssh_username = input("Enter your SSH username: ")
ssh_password = getpass.getpass("Enter your SSH password: ")
db_user = input("Enter your group name: ")
db_password = getpass.getpass("Enter your group password: ")

# Set SSH tunnel
tunnel = SSHTunnelForwarder(
('fries.it.uu.se', 22), #port = 22
    ssh_username=ssh_username,
    ssh_password=ssh_password,
    remote_bind_address=('127.0.0.1', 3306)
)
# Start SSH tunnel
tunnel.start()
    # Connect to MySQL database
mydb = pymysql.connect(
    host='127.0.0.1',
    user=db_user,
    password=db_password,
    port=tunnel.local_bind_port,
    db=db_user
)
# Excute MySQL statements
mycursor = mydb.cursor()
mycursor.execute("SHOW TABLES")
for x in mycursor:
    print(x)

DeptID = input("What department ID are you interested in? ")
mycursor.execute(
    "SELECT * FROM Department WHERE DeptID = %s",
    (DeptID,))
dept = mycursor.fetchone()

if dept is None:
    print("Department not found")

else:
    print("Department:", dept[2], "\nDeptID:", dept[0])

    mycursor.execute(
        "SELECT ProductID, Title, Price, Discount FROM Product WHERE DeptID = %s", 
        (DeptID,))
    dept = mycursor.fetchall()

    if dept is None:
        print("Not a leaf department")

        mycursor.execute(
            "SELECT Title FROM Department WHERE ParentDeptID = %s",
            (DeptID,))
        dept = mycursor.fetchall()

        if dept is None:
            print("No child found")

        else:
            for x in dept:
                print(x)
    else:
        for x in dept:
            discounted_price = x[2] * (1 - x[3] / 100)
            print("ProductID:", x[0], "\nTitle:", x[1], "\nDiscounted price:", discounted_price)

    
# Close MySQL and SSH connections
mydb.close()
tunnel.stop()


