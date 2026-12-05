APPS = {"in.swiggy.android": "Swiggy",
    "com.grofers.customerapp": "Blinkit",
    "com.zeptoconsumerapp": "Zepto"}
COUNTRY = "in"
LANG = "en"
DAYS_BACK = 90
MAX_PER_APP = 1000
BATCH = 200

import os

SENTIMENT_MODE = os.getenv("SENTIMENT_MODE", "model")
SENTIMENT_MODEL = "cardiffnlp/twitter-xlm-roberta-base-sentiment"