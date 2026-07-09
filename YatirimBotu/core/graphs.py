import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def save_price_chart(kod, prices, output_path='charts'):
    os.makedirs(output_path, exist_ok=True)
    fig, ax = plt.subplots(figsize=(6, 3))
    ax.plot(prices, color='royalblue')
    ax.set_title(kod)
    ax.set_xlabel('Zaman')
    ax.set_ylabel('Fiyat')
    fig.tight_layout()
    path = os.path.join(output_path, f'{kod}.png')
    fig.savefig(path)
    plt.close(fig)
    return path
