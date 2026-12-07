#InjectLab
A harmless, localhost-only demo of an SQL injection attack.
A fake login site has two pages: '/login_vulnerable' pastes typed text into its SQL, and '/login_safe' uses '?' placeholders. 'attack.py' tries a normal login, a wrong password, and two injections on both .
The vulnerable page lets the injections in without a password, and the safe page blocks them.

**Run:**
'''bash
python3 -m venv venv && source venv/bin/activate
pip install flask requests
chmod +x run.sh && ./run.sh
'''
