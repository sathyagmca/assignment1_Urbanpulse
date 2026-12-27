import mysql.connector

def get_connection():

    mydb = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Mysql@1234",
        database="urban_pulse_db"
    )

    return mydb