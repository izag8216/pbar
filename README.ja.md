<img src="assets/header.svg" width="100%" alt="pbar header">

<div align="center">

[![PyPI](https://img.shields.io/pypi/v/pbar-cli?style=flat-square&color=blue)](https://pypi.org/project/pbar-cli/)
[![Python](https://img.shields.io/badge/python-3.9+-blue.svg?style=flat-square)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg?style=flat-square)](LICENSE)

**外部依存ゼロ、10種類以上のビジュアルスタイルを持つ軽量プログレスバーライブラリ**

</div>

---

## 特徴

- **ゼロ依存** — 標準ライブラリのみ、外部パッケージ不要
- **10種類以上のスタイル** — fill、blocks、dots、braille、spinner、moonなど
- **ドロップインラッパー** — `for x in items:` を `for x in pbar(items):` に置き換えるだけ
- **手動更新モード** — イテレータ以外のループにも対応（コンテキストマネージャ）
- **TTY自動判定** — パイプ接続時は非表示、ターミナルではアニメーション表示
- **スレッドセーフ** — ロック付き更新
- **型ヒント完備** — mypy --strict クリーン

## インストール

```bash
pip install pbar-cli
```

## 使い方

```python
from pbar import pbar

# イテレータラッパー
for item in pbar(items, style="braille", desc="処理中"):
    process(item)

# 手動更新モード
with pbar(total=100, style="fill") as pb:
    for i in range(100):
        pb.update(1)
```

## ライセンス

MIT License. 詳細は [LICENSE](LICENSE) を参照。
