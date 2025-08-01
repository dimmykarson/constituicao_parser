# Parser da Constituição Federal 1988 🇧🇷

Extrai toda a hierarquia da Constituição Federal de 1988 – **Títulos → Capítulos → Seções → Subseções → Artigos → Caput / Parágrafos / Incisos / Alíneas / Itens** – gerando um **JSON** pronto para análise ou ingestão em bases de dados.

---

## ✨ Funcionalidades

| Camada                        | Capturado | Campo `codigo`               |
| ----------------------------- | --------- | ---------------------------- |
| Título                        | ✔️        | `{romano, valor}`            |
| Capítulo                      | ✔️        | `{romano, valor}`            |
| Seção / *Seção Única*         | ✔️        | `{romano, valor}` ou "única" |
| Subseção / *Subseção Única*   | ✔️        | idem                         |
| Artigo                        | ✔️        | `numero` (int)               |
| Caput                         | ✔️        | —                            |
| Parágrafo / *Parágrafo único* | ✔️        | `numero` ou "único"          |
| Inciso                        | ✔️        | `{romano, valor}`            |
| Alínea                        | ✔️        | `letra` (str)                |
| Item                          | ✔️        | `numero` (int)               |

> A saída é uma **lista** de dicionários aninhados com rubricas e o texto integral preservados.

---

## 📂 Estrutura do projeto

```text
.
├── app/
│   ├── __init__.py              # Marca o pacote
│   ├── parser.py                # Regex + funções de parsing
│   ├── cf2json.py               # CLI principal
│   └── __pycache__/             # (gerado automaticamente)
├── dataset/
│   └── cnf_compilada_ago_2025.txt   # Texto integral da CF‑88
├── resultado/                  # (Opc.) JSONs gerados pelo usuário
├── tests/
│   └── test_parser.py          # Testes unitários (pytest)
├── requirements.txt            # Dependências opcionais
├── LICENSE                     # Licença MIT
└── README.md                   # Este arquivo
```

---

## 🛠️ Requisitos

* Python **3.10+**
* Nenhuma dependência externa (apenas `re`, `pathlib`, `json`).
* (Opcional) [`rich`](https://github.com/Textualize/rich) para JSON colorido.

Instalação opcional:

```bash
pip install -r requirements.txt   # instala rich + pytest, se desejar
```

---

## 🚀 Como usar

### 1. Criar e ativar sua *venv* (opcional)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Gerar o JSON

#### Executando da raiz do projeto (recomendado)

```bash
python -m app.cf2json \
  --fonte dataset/cnf_compilada_ago_2025.txt \
  --saida resultado/estrutura_cf.json
```

Ao concluir você verá:

```
✅ Estrutura salva em resultado/estrutura_cf.json
```

Para explorar o resultado:

```bash
jq '.' resultado/estrutura_cf.json | less -R   # se tiver jq
python3 -m json.tool resultado/estrutura_cf.json | less
```

---

## 🧪 Testes

```bash
python3 -m pytest -q    # roda todos os testes em ./tests
```

---

## 📈 Roadmap

* [ ] CLI com filtros (ex.: `--artigo 5`)
* [ ] Exportação para CSV/Parquet
* [ ] Suporte a Emendas Constitucionais posteriores
* [ ] Documentação Sphinx + diagramas Mermaid

---

## 🤝 Contribuindo

1. **Fork** 🍴
2. Crie uma branch: `git checkout -b feature/minha-feature`
3. Commit: `git commit -m 'feat: minha feature'`
4. Push: `git push origin feature/minha-feature`
5. Abra um Pull Request 🚀

---

## 📜 Licença

Distribuído sob a licença **MIT**. Veja `LICENSE` para mais detalhes.

---

## 👨‍💻 Autor

**Dimmy Magalhães** · [github.com/dimmykarson](https://github.com/dimmykarson)

Analista de Sistemas — TJ‑PI
