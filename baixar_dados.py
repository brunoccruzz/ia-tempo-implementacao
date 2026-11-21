"""Baixa os dados brutos das duas rodadas do estudo METR, em versões fixas.

- Rodada 1 (início de 2025): Becker et al. (2025), 16 desenvolvedores, 246 tarefas.
- Rodada 2 (fim de 2025): continuação do METR (fev/2026), 57 desenvolvedores.

As bases não declaram licença, por isso o repositório da equipe NÃO redistribui
os arquivos: este script baixa cada um do repositório original, fixado no commit
usado no artigo, e confere o hash SHA-256.

Uso:  python baixar_dados.py
"""
import hashlib
import pathlib
import urllib.request

BRUTOS = pathlib.Path(__file__).parent / "dados" / "brutos"

FONTES = [
    {
        "nome": "Rodada 1 (início de 2025)",
        "url": "https://raw.githubusercontent.com/METR/Measuring-Early-2025-AI-on-Exp-OSS-Devs/"
               "7ff2d7670235f531dff77eff58355bd77392f396/data_complete.csv",
        "sha256": "1493fc46dc379b15d2c39273fa7a7ee98767ff0d90dea113f300d7338f165746",
        "destino": BRUTOS / "rodada1_inicio2025.csv",
    },
    {
        "nome": "Rodada 2 (fim de 2025)",
        "url": "https://raw.githubusercontent.com/METR/Measuring-Late-2025-AI-on-OSS-Devs/"
               "55f007216a26493f0a9b7650ab3191cad7fb9e7f/data.csv",
        "sha256": "fa238b373596d5c7538f4203dd1cb316f66c1b460b11485eded6bc74430b3ceb",
        "destino": BRUTOS / "rodada2_fim2025.csv",
    },
]


def main() -> None:
    BRUTOS.mkdir(parents=True, exist_ok=True)
    for f in FONTES:
        with urllib.request.urlopen(f["url"], timeout=60) as resp:
            conteudo = resp.read()
        sha = hashlib.sha256(conteudo).hexdigest()
        if sha != f["sha256"]:
            raise SystemExit(f"{f['nome']}: hash diferente do esperado ({sha}); o arquivo de origem mudou?")
        f["destino"].write_bytes(conteudo)
        print(f"OK {f['nome']}: {f['destino'].name} ({len(conteudo)} bytes, sha256={sha[:12]}...)")


if __name__ == "__main__":
    main()
