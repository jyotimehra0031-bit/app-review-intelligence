import re
THEMES = {
    "Delivery & delays": ["deliver", "delevery", "late", "delay", "rider", "partner", "wait", "never arrived", "not received"],
    "Payments & refunds": ["payment", "refund", "money", "upi", "deduct", "charged", "paid"],
    "App bugs & crashes": ["crash", "bug", "glitch", "hang", "not working", "error", "stuck", "loading"],
    "Customer support": ["support", "customer care", "help line", "helpline", "no response", "not responding", "complaint"],
    "Pricing & fees": ["price", "expensive", "costly", "fee", "overpriced", "rate", "zyada", "extra charge", "packing fee"],
    "Product quality & missing items": ["quality", "stale", "rotten", "expired", "damag", "missing", "wrong", "dirty", "incorrect", "dry", "dying"],
    "Order cancellations": ["cancel"],
    "Login & OTP": ["login", "otp", "sign in", "password"],
    "Offers & coupons": ["offer", "offar", "coupon", "discount", "cashback", "promo"],
}


def tag_themes(text):
    text = (text or "").lower()
    found = []
    for theme, keywords in THEMES.items():
        for kw in keywords:
            if re.search(r"\b" + re.escape(kw), text):
                found.append(theme)
                break
    return found