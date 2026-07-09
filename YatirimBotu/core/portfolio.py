from core.storage import list_portfolio_positions


def calculate_portfolio_value(current_prices=None):
    positions = list_portfolio_positions()
    if not positions:
        return 0.0

    total = 0.0
    for kod, adet, maliyet, _ in positions:
        price = None
        if current_prices:
            price = current_prices.get(kod)
        if price is None:
            price = maliyet
        total += float(adet) * float(price)
    return total


def format_portfolio_value(current_prices=None):
    value = calculate_portfolio_value(current_prices=current_prices)
    return f"📦 Portföy değeri: {value:.2f} TL"
