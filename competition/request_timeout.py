# Stop a stalled server from freezing the bot: every request gives up after 30 s. Works on a running bot.
# %run -i request_timeout.py
import requests

if not hasattr(requests.Session, "_qtc_orig"):
    requests.Session._qtc_orig = requests.Session.request

    def _request(self, *a, **k):
        k["timeout"] = k.get("timeout") or 30
        return requests.Session._qtc_orig(self, *a, **k)
    requests.Session.request = _request
print("requests now time out after 30 s")
