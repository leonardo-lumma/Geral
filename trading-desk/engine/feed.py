"""Precos publicos ao vivo. So leitura, sem chave, sem conta: nao existe codigo de ordem real neste projeto."""
import time
import pandas as pd, requests

BIN = "https://data-api.binance.vision/api/v3/"
OKX = "https://www.okx.com/api/v5/public/funding-rate-history"


class Feed:
    def __init__(self):
        self.s = requests.Session()
        self.s.mount("https://", requests.adapters.HTTPAdapter(max_retries=3))

    def _get(self, url, **p):
        r = self.s.get(url, params=p, timeout=15)
        r.raise_for_status()
        return r.json()

    def agora(self):
        return pd.Timestamp(time.time(), unit="s", tz="UTC")

    def velas(self, s, funding=False):
        """Velas de 1h. A ultima pode estar aberta; quem usa deve cortar."""
        d = pd.DataFrame([k[:8] for k in self._get(BIN + "klines", symbol=s, interval="1h", limit=1000)],
                         columns=["t", "open", "high", "low", "close", "volume", "ct", "quote"])
        d.index = pd.to_datetime(d.pop("t"), unit="ms", utc=True)
        d = d.drop(columns="ct").astype(float)
        d["funding"] = float("nan")
        if funding:  # a Binance futuros bloqueia este servidor; usamos OKX e isso fica anotado
            j = self._get(OKX, instId=s.replace("USDT", "-USDT-SWAP"), limit=100)["data"]
            f = pd.Series({pd.Timestamp(int(x["fundingTime"]), unit="ms", tz="UTC"): float(x["realizedRate"]) for x in j}, dtype=float)
            d["funding"] = f.reindex(d.index)
        return d

    def cotacao(self, s):
        """(compra, venda, hora do ultimo negocio)."""
        b = self._get(BIN + "ticker/bookTicker", symbol=s)
        t = self._get(BIN + "aggTrades", symbol=s, limit=1)[0]["T"]
        return float(b["bidPrice"]), float(b["askPrice"]), pd.Timestamp(t, unit="ms", tz="UTC")
