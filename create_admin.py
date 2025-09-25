# create_admin.py
import getpass
import sys
import auth

def usage():
    print("Usage: python create_admin.py email [password]")
    print("If password is omitted, you'll be prompted securely.")
    sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        usage()
    email = sys.argv[1]
    if len(sys.argv) >= 3:
        password = sys.argv[2]
    else:
        password = getpass.getpass(f"Password for {email}: ")

    # Make sure DB/table exists
    auth.init_db()

    # If user exists, promote to admin. Otherwise create+promote.
    user = auth.get_user_by_email(email)
    if user:
        auth.make_admin(email)
        print(f"Promoted existing user '{email}' to admin.")
    else:
        created = auth.register_user(email, password)
        if not created:
            print("Failed to create user (email may already exist). Exiting.")
            sys.exit(2)
        auth.make_admin(email)
        print(f"Created user and promoted '{email}' to admin.")
