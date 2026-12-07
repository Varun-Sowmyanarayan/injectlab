import requests
# Loads the tool that lets this script send logins to our fake website.

BASE = "http://127.0.0.1:5003"
# The address of our fake site. 127.0.0.1 means your own computer, port 5003.

TESTS = [
    # A list of login attempts to try. Each one is (label, username, password).

    ("Normal login (correct password)", "alice", "alicepass123"),
    # A real login with the right password. It should work on both pages.

    ("Wrong password", "alice", "wrongpass"),
    # A real user with the wrong password. It should fail on both pages.

    ("Injection 1: ' OR '1'='1' --", "' OR '1'='1' --", "anything"),
    # Trick text in the username box. It makes the SQL say "OR 1=1", which is always true, and -- cuts off the password check.

    ("Injection 2: admin' --", "admin' --", "anything"),
    # The username "admin' --" closes the name early, and -- hides the password check, so no password is needed.
]


def try_login(page, username, password):
    # Starts a small reusable block that sends one login attempt.

    response = requests.post(
        BASE + page,
        # The full address, for example http://127.0.0.1:5003/login_vulnerable.

        data={"username": username, "password": password},
        # The username and password to send, like filling in a login form.

        timeout=5,
        # Give up after 5 seconds so the script never hangs.
    )

    return response.json()
    # Turns the site's reply into a Python dictionary and hands it back.


print("=== InjectLab report ===")
# Prints the report title.

for label, username, password in TESTS:
    # Goes through each login attempt in the list, one at a time.

    print(f"\nTest: {label}")
    # Prints a blank line, then the name of this test.

    for page in ["/login_vulnerable", "/login_safe"]:
        # Tries the same attempt on both login pages.

        result = try_login(page, username, password)
        # Sends the attempt and stores the site's reply.

        if result["success"]:
            # If the site said the login worked...

            outcome = f"LOGGED IN as {result['user']} ({result['role']})"
            # ...write down who got in and with which role.

        else:
            # If the site said the login failed...

            outcome = "blocked"
            # ...write down "blocked".

        print(f"  {page:<18} -> {outcome}")
        # Prints the page name and the outcome on one line, lined up neatly.

        if page == "/login_vulnerable":
            # Only for the vulnerable page...

            print(f"     SQL that ran: {result['query']}")
            # ...also print the exact SQL, so you can see how the trick text changed it.

print("\n=== End of report ===")
# Prints the closing line.