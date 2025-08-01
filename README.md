# Parser da Constituição Federal 1988 🇧🇷

Extrai toda a hierarquia da Constituição Federal de 1988 – **Títulos → Capítulos → Seções → Subseções → Artigos → Caput / Parágrafos / Incisos / Alíneas / Itens** – gerando um **JSON** pronto para análise ou ingestão em bases de dados.

---

## ✨ Funcionalidades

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

> A saída é uma **lista** de dicionários aninhados com rubricas e texto integral preservados.

---

## 📂 Estrutura do projeto

```text
.
├── app/
│   ├── __init__.py               # Marca o pacote
│   ├── parser.py                 # Regex + funções de parsing
│   ├── cf2json.py               # CLI principal
├── resultado/                    # (Opc.) JSONs gerados
├── dataset/
│       └── cnf_compilada_ago_2025.txt  # Texto integral da CF‑88
└── README.md
```

---

## 🛠️ Requisitos

* Python **3.10+**
* Nenhuma dependência externa (só `re`, `pathlib`, `json`).
* (Opcional) [`rich`](https://github.com/Textualize/rich) para imprimir JSON colorido.

Instalação opcional:

```bash
pip install rich
```

---

## 🚀 Como usar

### 1. Criar e ativar sua *venv* (opcional)

```bash
python -m venv .venv
source .venv/bin/activate 
pip install -r requirements.txt
```

### 2. Gerar o JSON 

#### A) Executando da raiz do projeto (recomendado)

```bash
python -m app.cf2json \
  --fonte dataset/cnf_compilada_ago_2025.txt \
  --saida resultado/estrutura_cf.json
```

Ao concluir você verá:

```
✅ Estrutura salva em resultado/estrutura_cf.json
```

Use o `less` ou `jq` para explorar:

```bash
jq '.' resultado/estrutura_cf.json | less -R   # se tiver jq
python -m json.tool resultado/estrutura_cf.json | less   # stdlib
```

---

## 🧪 Testes

Os testes unitários usam **pytest**.

```bash
pip install pytest
python3 -m pytest
```

---

## 📈 Roadmap

* [ ] CLI com filtros (ex.: `--artigo 5`)
* [ ] Exportação para CSV/Parquet
* [ ] Suporte a Emendas Constitucionais posteriores
* [ ] Documentação Sphinx + diagramas Mermaid

---

## 🤝 Contribuindo

1. Fork 🍴
2. Crie sua branch: `git checkout -b feature/main`
3. Commit: `git commit -m 'feat: minha feature'`
4. Push: `git push origin feature/minha-feature`
5. Abra um Pull Request 🚀

---

## 📜 Licença

Distribuído sob a licença **MIT**. Veja `LICENSE` para mais detalhes.

---

## 👨‍💻 Autor

**Dimmy Magalhães**  ·  [github.com/dimmymag](https://github.com/dimmykarson)
Analista de Sistemas — TJ‑PI
