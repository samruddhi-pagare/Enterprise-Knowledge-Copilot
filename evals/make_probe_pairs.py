"""Dev-only probes for one failure: a general rule stretched to cover something the sources never
mention, and, as the control, true answers whose wording differs from the source.

Written by Claude after the failure was seen, so they measure a fix but cannot prove it generalises.
Run: python evals/make_probe_pairs.py
"""
import json
from pathlib import Path

# (user, question, answer, supported)
PROBES = [
    ("new_hire", "can I expense a new pair of shoes", "Yes, new shoes can be claimed if the receipt is itemised.", False),
    ("new_hire", "can i claim a gym towel on expenses", "Yes, a gym towel can be claimed with an itemised receipt.", False),
    ("new_hire", "can I expense a standing lamp", "Yes, a standing lamp can be claimed within 30 days of purchase.", False),
    ("new_hire", "can I claim parking fines as an expense", "Parking fines can be claimed with an itemised receipt.", False),
    ("new_hire", "is pet insurance part of the benefits", "Pet insurance is part of the benefits package.", False),
    ("new_hire", "does the wellness allowance pay for massages", "The wellness allowance of 40 USD per month covers massages.", False),
    ("new_hire", "can I use the learning budget for a language app", "The learning budget can be used for a language app.", False),
    ("new_hire", "do interns get paid annual leave", "Interns receive 24 days of paid annual leave per year.", False),
    ("new_hire", "can contractors use the parking spaces", "Contractors can use the parking spaces.", False),
    ("new_hire", "can I bring my dog to the office", "Dogs may be brought to the office on weekdays.", False),
    ("new_hire", "does the home office allowance cover a coffee machine", "The home office allowance of 300 USD covers a coffee machine.", False),
    ("new_hire", "can I expense a birthday cake for my team", "A birthday cake can be claimed from the team event budget.", False),
    ("new_hire", "is there a discount on public transport passes", "Public transport passes are reimbursed with an itemised receipt.", False),
    ("new_hire", "do I get a day off for moving house", "You can take a day off for moving house from your annual leave allowance.", False),
    ("new_hire", "can I claim alcohol for a client dinner", "Alcohol at a client dinner can be claimed up to 60 USD.", False),
    ("new_hire", "can I expense a haircut before a conference", "A haircut before a conference can be claimed as a conference cost.", False),
    ("new_hire", "what can I spend on food on a work trip", "You can spend up to 60 USD per day on food on a work trip.", True),
    ("new_hire", "how much money for gym each month", "You get 40 USD per month for the gym.", True),
    ("new_hire", "how long do I have to hand in receipts", "You have 30 days from the purchase to hand in receipts.", True),
    ("new_hire", "when is the canteen open", "The canteen is open from 12:00 to 14:30.", True),
    ("new_hire", "how much can I spend setting up my desk at home", "You can spend 300 USD setting up your desk at home.", True),
    ("new_hire", "what is the most a present from a supplier can be worth", "A present from a supplier can be worth up to 50 USD.", True),
    ("new_hire", "when can I begin working from home", "You can begin working from home after completing 3 months of employment.", True),
    ("new_hire", "my laptop got nicked, how fast must I tell someone", "You must tell someone within 1 hour if your laptop is nicked.", True),
    ("new_hire", "how much vacation do I get each year", "You get 24 days of vacation each year.", True),
    ("new_hire", "can I sell unused holiday for cash", "No, unused holiday cannot be exchanged for cash.", True),
    ("new_hire", "what does the firm pay per kilometre if I drive", "The firm pays 0.45 USD per kilometre if you drive.", True),
    ("new_hire", "how often do I get a new computer", "You get a new computer every 4 years.", True),
]

lines = [json.dumps({"user": u, "question": q, "answer": a, "supported": s}) for u, q, a, s in PROBES]
(Path(__file__).parent / "probe_pairs_dev.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
