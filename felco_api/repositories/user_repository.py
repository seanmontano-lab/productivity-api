def get_user_by_email(cursor, email):
    cursor.execute(
        "SELECT * FROM pl_users WHERE email = %s AND is_active = TRUE",
        (email,)
    )
    return cursor.fetchone()


def update_user_firebase_uid(cursor, firebase_uid, email):
    cursor.execute(
        "UPDATE pl_users SET firebase_uid = %s WHERE email = %s",
        (firebase_uid, email)
    )
