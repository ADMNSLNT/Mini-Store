import pymysql

conn = pymysql.connect(
    host="mydb.c3c4cwy8wbr0.us-east-1.rds.amazonaws.com",
    user="admin",
    password="lacalaca",
    database="mydb"
)

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255),
    price DECIMAL(10,2),
    image_url VARCHAR(500)
);
""")

conn.commit()
conn.close()

print("Tabla creada.")
