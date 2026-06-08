"""
test_csv.py — Test CSV export with dummy contacts.
No API calls made — just checks if personalized_intro saves correctly.
"""

from utils.reporter import export_csv

# Fake contacts — same structure as real pipeline output
dummy_contacts = [
    {
        "name": "Harshil Mathur",
        "title": "CEO",
        "email": "harshil@razorpay.com",
        "company": "razorpay.com",
        "domain": "razorpay.com",
        "linkedin_url": "https://linkedin.com/in/harshilmathur",
        "personalized_intro": "Razorpay's rapid expansion across Southeast Asia and its ambition to become the payments backbone for emerging markets makes your growth trajectory particularly compelling."
    },
    {
        "name": "Akash Sinha",
        "title": "VP of Marketing",
        "email": "akash@cashfree.com",
        "company": "cashfree.com",
        "domain": "cashfree.com",
        "linkedin_url": "https://linkedin.com/in/akashsinha",
        "personalized_intro": "Cashfree's focus on instant settlements and API-first payments infrastructure positions it uniquely to capture the next wave of fintech growth in India."
    },
    {
        "name": "Tim McDonnell",
        "title": "Director of Sales",
        "email": "tim@adyen.com",
        "company": "adyen.com",
        "domain": "adyen.com",
        "linkedin_url": "",
        "personalized_intro": ""  # empty — tests fallback case
    },
]

csv_path = export_csv(dummy_contacts, "stripe.com")
print(f"\nOpen this file and check the personalized_intro column: {csv_path}")