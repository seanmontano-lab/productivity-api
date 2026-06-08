import mysql.connector


def get_db():
    return mysql.connector.connect(
        host="192.168.2.136",
        user="sfa_dev2",
        password="SFAdev@2026",
        database="SFA_DEV2"
    )
