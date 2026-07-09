from core.storage import add_alert


def check_alerts(asset_result, current_price):
    if not asset_result.get("veri_var"):
        return []

    alerts = []
    if asset_result.get("guncel") and current_price and asset_result["guncel"] <= current_price:
        pass

    return alerts
