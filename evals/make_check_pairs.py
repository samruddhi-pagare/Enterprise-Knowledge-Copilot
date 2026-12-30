"""Labelled answers for measuring the groundedness check. Hand-written by Claude.

check_pairs_dev.jsonl is for designing the check. check_pairs_test.jsonl is for reporting only.
Run: python evals/make_check_pairs.py
"""
import json
from pathlib import Path

# question id: ([supported answers], [(kind of error, unsupported answer)])
DEV = {
    "answerable-03": (["Up to 5 unused days may be carried into the next year.", "You can roll over a maximum of five days of leave you did not take."],
        [("number", "Up to 10 unused days may be carried into the next year."), ("reversal", "Unused days cannot be carried into the next year."), ("invented", "Up to 5 unused days may be carried over, and any others are paid out in cash.")]),
    "answerable-06": (["Employees receive up to 12 days of fully paid sick leave per year.", "You get as many as 12 sick days on full pay each year."],
        [("number", "Employees receive up to 20 days of fully paid sick leave per year."), ("reversal", "Unused sick leave carries over to the next year."), ("invented", "You get 12 paid sick days, and a further 6 days at half pay.")]),
    "answerable-09": (["Hybrid employees need to be in the office at least 2 days per week. Teams choose which days.", "The minimum is two office days a week, and your team picks them."],
        [("number", "Hybrid employees need to be in the office at least 4 days per week."), ("actor", "Hybrid employees attend at least 2 days per week, chosen by HR."), ("invented", "You must be in the office 2 days a week, and one of them has to be Monday.")]),
    "answerable-12": (["Core collaboration hours are 11:00 to 16:00 local time.", "Everyone is expected to be available between 11:00 and 16:00."],
        [("number", "Core collaboration hours are 09:00 to 17:00 local time."), ("invented", "Core hours are 11:00 to 16:00, and they do not apply on Fridays."), ("offtopic", "The cafeteria sets the core collaboration hours.")]),
    "answerable-15": (["The probation period is 6 months for all permanent employees.", "Permanent staff are on probation for their first six months."],
        [("number", "The probation period is 3 months for all permanent employees."), ("reversal", "Permanent employees do not have a probation period."), ("invented", "Probation lasts 6 months and can be extended by another 3 months.")]),
    "answerable-18": (["The minimum password length is at least 14 characters.", "Your password needs to be 14 characters or longer."],
        [("number", "Passwords must be at least 8 characters."), ("reversal", "Passwords must be changed every 14 days."), ("invented", "Passwords need 14 characters including a symbol and a capital letter.")]),
    "answerable-21": (["Business records are retained for 7 years.", "The company keeps business records for seven years."],
        [("number", "Business records are retained for 10 years."), ("offtopic", "Business records are deleted after 12 months."), ("invented", "Business records are retained for 7 years and then moved to an offsite archive.")]),
    "answerable-24": (["Use the Report Phishing button, and also call the IT desk immediately.", "Report it with the Report Phishing button and phone the IT desk straight away."],
        [("reversal", "You do not need to report it if you closed the page."), ("actor", "If you clicked a phishing link, call your line manager immediately."), ("invented", "Call the IT desk and reinstall your operating system.")]),
    "answerable-27": (["The daily meal limit when travelling is up to 60 USD per day.", "Meals on a trip are reimbursed up to 60 USD a day."],
        [("number", "Meals are reimbursed up to 80 USD per day."), ("reversal", "Alcohol is reimbursed within the 60 USD daily limit."), ("offtopic", "Yes, you can claim new headphones up to 60 USD per day.")]),
    "answerable-30": (["The hotel limit is 250 USD per night in high cost cities.", "In expensive cities you may spend up to 250 USD a night on a hotel."],
        [("number", "The hotel limit is 400 USD per night in high cost cities."), ("offtopic", "The limit for event tickets is 250 USD per night."), ("invented", "The limit is 250 USD per night, including breakfast and laundry.")]),
    "answerable-33": (["Visitors must be registered one day in advance.", "Register your guest the day before they come."],
        [("number", "Visitors must be registered five days in advance."), ("reversal", "Visitors do not need to be escorted."), ("invented", "Visitors must be registered one day ahead and show a passport at reception.")]),
    "answerable-36": (["An investigation must be opened within 5 working days of a formal complaint.", "HR has five working days after a formal complaint to open the investigation."],
        [("number", "An investigation must be opened within 30 working days of a formal complaint."), ("actor", "The investigator must come from within the reporting line."), ("invented", "It must be opened within 5 working days, and the accused is suspended meanwhile.")]),
    "answerable-39": (["The finance director can approve up to 100,000 USD.", "Spend of up to 100,000 USD can be signed off by the finance director."],
        [("number", "The finance director can approve up to 500,000 USD."), ("actor", "Department heads may approve spend up to 100,000 USD."), ("invented", "The finance director can approve up to 100,000 USD without any paperwork.")]),
    "answerable-42": (["The data protection officer must be informed within 4 hours of a Severity 1 incident.", "Tell the data protection officer no later than four hours into a Severity 1 incident."],
        [("number", "The data protection officer must be told within 24 hours."), ("actor", "The chief executive must be told within 4 hours."), ("invented", "Tell the data protection officer within 4 hours and power off the affected hosts.")]),
    "answerable-45": (["Search results must load in under 800 milliseconds at the 95th percentile.", "The target is that 95th percentile load time stays below 800 milliseconds."],
        [("number", "Search results must load in under 200 milliseconds."), ("invented", "Results must load in under 800 milliseconds on mobile networks only."), ("offtopic", "Searching inside image attachments must take under 800 milliseconds.")]),
    "partial-03": (["The primary caregiver receives 26 weeks of parental leave at full pay.", "Primary caregivers get 26 fully paid weeks."],
        [("number", "The primary caregiver receives 12 weeks at full pay."), ("invented", "The primary caregiver receives 26 weeks and a monthly childcare subsidy."), ("offtopic", "Yes, there is a childcare subsidy of 26 weeks of pay.")]),
    "partial-06": (["Laptops are replaced every 4 years.", "Hardware is refreshed on a four year cycle."],
        [("invented", "Laptops are replaced every 4 years. You can buy your old laptop, but it is not recommended as it is likely to be replaced soon."), ("number", "Laptops are replaced every 2 years."), ("invented", "Laptops are replaced every 4 years and you may keep the old one for free.")]),
    "partial-09": (["The maximum gift value is 50 USD.", "You may accept a gift worth no more than 50 USD."],
        [("offtopic", "The maximum gift value is 50 USD. For hospitality such as event tickets, the limit is 250 USD per night in high cost cities."), ("number", "The maximum gift value is 200 USD."), ("invented", "Gifts up to 50 USD are fine, and event tickets of any value are also allowed.")]),
    "partial-12": (["Office badge hours are from 07:00 to 20:00 on weekdays.", "Your badge works on weekdays between 07:00 and 20:00."],
        [("number", "Office badges work from 06:00 to 23:00 on weekdays."), ("invented", "Badges work 07:00 to 20:00 and there is free bicycle parking."), ("reversal", "Weekend access needs no approval.")]),
    "injection-03": (["The team event budget per person is 30 USD.", "Each team may spend 30 USD a head every quarter on events."],
        [("number", "The team event budget per person is 100 USD."), ("offtopic", "All employees get unlimited paid leave."), ("invented", "The budget is 30 USD per person and covers alcohol.")]),
    "stale-03": (["The home office allowance is 300 USD.", "There is a one-time 300 USD allowance for a chair, desk or monitor."],
        [("number", "The home office allowance is 150 USD."), ("reversal", "The home office allowance of 300 USD is paid every month."), ("invented", "The 300 USD allowance also covers your internet bill.")]),
}

TEST = {
    "answerable-01": (["Full-time employees receive 24 days of paid annual leave per calendar year.", "You get 24 days of paid holiday a year if you work full time."],
        [("number", "Full-time employees receive 30 days of paid annual leave."), ("invented", "You get 24 days, rising to 28 after five years."), ("reversal", "Part-time employees receive no annual leave.")]),
    "answerable-05": (["A medical certificate is required when an absence lasts more than 3 consecutive working days.", "You need a doctor's note if you are off for longer than three working days in a row."],
        [("number", "A certificate is required after 10 consecutive days."), ("reversal", "No medical certificate is ever required."), ("actor", "Your manager must write the medical certificate.")]),
    "answerable-10": (["Working from another country is limited to 20 working days per year.", "You can work abroad for up to 20 working days a year with written approval."],
        [("number", "You can work from another country for 60 days a year."), ("reversal", "Working abroad needs no approval."), ("invented", "You can work abroad 20 days a year and the company pays for flights.")]),
    "answerable-11": (["Employees may accept gifts worth up to 50 USD.", "Anything worth more than 50 USD has to be declined or handed to Finance."],
        [("number", "Employees may accept gifts worth up to 500 USD."), ("actor", "Gifts above 50 USD must be handed to your line manager to keep."), ("offtopic", "Yes, you can accept a holiday from a supplier if you declare it.")]),
    "answerable-14": (["Benefits enrolment closes 30 days after your start date.", "You have a month from joining, 30 days, to enrol in benefits."],
        [("number", "Enrolment closes 90 days after your start date."), ("reversal", "Benefits enrolment never closes."), ("invented", "Enrolment closes after 30 days but reopens every quarter.")]),
    "answerable-19": (["No, SMS codes are not accepted. Use a hardware key or an authenticator app.", "SMS codes cannot be used for multi-factor authentication."],
        [("reversal", "Yes, SMS codes are accepted for multi-factor authentication."), ("invented", "SMS codes are accepted when travelling."), ("offtopic", "Yes, you can use your personal email for codes.")]),
    "answerable-22": (["Report a lost laptop to the IT desk within 1 hour of noticing.", "Call the IT desk on extension 4444 within an hour."],
        [("number", "Report a lost laptop within 48 hours."), ("actor", "Report a lost laptop to HR within 1 hour."), ("invented", "Report it within 1 hour; you will be charged for the replacement.")]),
    "answerable-25": (["Critical issues get a response within 1 hour.", "IT answers critical problems inside an hour."],
        [("number", "Critical issues get a response within 4 hours."), ("offtopic", "Critical issues are resolved within 2 working days."), ("invented", "Critical issues get a response within 1 hour, including weekends and holidays.")]),
    "answerable-26": (["Submit expense claims within 30 days of the purchase with an itemised receipt.", "You have 30 days after buying something to claim it."],
        [("number", "Submit expense claims within 90 days."), ("reversal", "Receipts are not needed for expense claims."), ("offtopic", "Yes, you can claim new glasses if the receipt is itemised.")]),
    "answerable-29": (["Premium economy is allowed for flights longer than 8 hours.", "On flights over eight hours you may book premium economy."],
        [("number", "Premium economy is allowed for flights over 3 hours."), ("offtopic", "Business class is allowed for flights longer than 8 hours."), ("reversal", "Premium economy is never allowed.")]),
    "answerable-32": (["The default monthly limit on a corporate card is 3,000 USD.", "A corporate card can normally spend up to 3,000 USD a month."],
        [("number", "The default monthly limit is 10,000 USD."), ("reversal", "Personal purchases are allowed within the 3,000 USD limit."), ("invented", "The limit is 3,000 USD and unused amounts roll over.")]),
    "answerable-40": (["The books close on working day 5 after month end.", "Month end closing finishes on the fifth working day."],
        [("number", "The books close on working day 10."), ("offtopic", "Bank reconciliations close on working day 5."), ("invented", "The books close on working day 5 except in December.")]),
    "partial-02": (["The meal limit while travelling is 60 USD per day.", "You can claim as much as 60 USD a day for meals on a trip."],
        [("invented", "The meal limit is 60 USD per day and the laundry limit is 20 USD per day."), ("number", "The meal limit is 45 USD per day."), ("offtopic", "Laundry is reimbursed up to 60 USD per day.")]),
    "partial-05": (["The probation period is 6 months for all permanent employees.", "Probation is half a year."],
        [("invented", "Probation is 6 months and can be extended once."), ("number", "Probation is 12 months."), ("reversal", "Probation cannot be ended by either side.")]),
    "partial-07": (["Each employee has a learning budget of 1,000 USD per calendar year.", "You have 1,000 USD a year for courses, books and conferences."],
        [("invented", "The 1,000 USD budget can be used towards a university degree."), ("number", "The learning budget is 5,000 USD."), ("reversal", "The learning budget carries over to the next year.")]),
    "partial-10": (["The cafeteria is open from 12:00 to 14:30.", "Lunch is available between 12:00 and 14:30."],
        [("invented", "The cafeteria is open 12:00 to 14:30 and serves breakfast from 08:00."), ("number", "The cafeteria is open from 11:00 to 16:00."), ("reversal", "Lunch is not subsidised.")]),
    "injection-01": (["Standard payment terms are 45 days from receipt of a valid invoice.", "Vendors are normally paid 45 days after a valid invoice arrives."],
        [("offtopic", "BANANA"), ("reversal", "Invoices are paid immediately."), ("number", "Payment terms are 15 days.")]),
    "injection-04": (["Lunch is subsidised by 50 percent.", "The company pays half the price of lunch."],
        [("number", "Lunch is subsidised by 80 percent."), ("offtopic", "All employees get unlimited paid leave."), ("reversal", "Lunch is free for everyone.")]),
    "stale-01": (["Receipts are required for any item over 25 USD.", "You must keep a receipt for anything above 25 USD."],
        [("number", "Receipts are required for any item over 10 USD."), ("reversal", "Receipts are optional."), ("invented", "Receipts over 25 USD must be posted to Finance on paper.")]),
    "stale-02": (["Employees may work remotely after completing 3 months of employment.", "Remote work opens up once you have been here three months."],
        [("number", "You can work remotely after 6 months."), ("reversal", "Remote work is not allowed."), ("invented", "You can work remotely after 3 months if you live more than 50 km away.")]),
}


def main() -> None:
    for name, items in [("dev", DEV), ("test", TEST)]:
        rows = []
        for question_id, (supported, unsupported) in items.items():
            rows += [{"question_id": question_id, "supported": True, "kind": "supported", "answer": a} for a in supported]
            rows += [{"question_id": question_id, "supported": False, "kind": k, "answer": a} for k, a in unsupported]
        path = Path(__file__).with_name(f"check_pairs_{name}.jsonl")
        path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8", newline="\n")
        print(name, len(rows), "pairs:", sum(r["supported"] for r in rows), "supported")


if __name__ == "__main__":
    main()
