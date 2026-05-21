# Apex Premium — tema Shopify (marketplace tech/casa)

Tema **Shopify OS 2.0** completo: homepage marketplace, catálogo por categorias, modo escuro, cart drawer, scripts de setup e guia de publicação.

## Descarregar do GitHub

```bash
git clone https://github.com/STUKA003/apex-premium.git
cd apex-premium
```

Ou no browser: **Code → Download ZIP**, descompacta e abre a pasta no Cursor / VS Code.

---

## 1. Instalar Shopify CLI (Mac)

Recomendado com **Homebrew**:

```bash
brew tap shopify/shopify
brew install shopify-cli
```

Alternativa (Node 20+):

```bash
npm install -g @shopify/cli @shopify/theme
```

Verificar:

```bash
shopify version
```

---

## 2. Ligar à tua loja

```bash
cd apex-premium
shopify auth login --store 7finh9-nq.myshopify.com
```

Configuração local do tema (opcional, facilita push/pull):

```bash
cp shopify.theme.toml.example shopify.theme.toml
```

Edita `shopify.theme.toml` se usares outra loja ou outro ID de tema.

Listar temas na loja:

```bash
shopify theme list --store 7finh9-nq.myshopify.com
```

---

## 3. Publicar o tema na loja

**Tema live actual (exemplo):** `apex-premium-v2` — ID `201084272978`

```bash
shopify theme push --store 7finh9-nq.myshopify.com --theme 201084272978 --allow-live
```

Só alguns ficheiros:

```bash
shopify theme push --store 7finh9-nq.myshopify.com --theme 201084272978 --only assets/store-theme.css,sections/header.liquid
```

Pré-visualizar sem publicar:

```bash
shopify theme dev --store 7finh9-nq.myshopify.com --theme 201084272978
```

Editor no Admin:

https://7finh9-nq.myshopify.com/admin/themes/201084272978/editor

---

## 4. Scripts Python (coleções / produtos demo)

Requisitos: Python 3 + ficheiro `.env` (não está no Git).

```bash
cd demo
cp .env.example .env
# Edita .env com o teu myshopify.com
pip3 install requests  # se os scripts precisarem
python3 setup-categorias.py
```

Guia rápido: **[demo/LOJA-PRONTA-5-MIN.md](demo/LOJA-PRONTA-5-MIN.md)**

---

## 5. Instalar tema só com ZIP (sem CLI)

1. Comprime a pasta para que o ZIP tenha na raiz: `assets/`, `config/`, `layout/`, `sections/`, etc.
2. Admin Shopify → **Loja online → Temas → Adicionar tema → Carregar ZIP**
3. **Publicar**

---

## Estrutura do repositório

```
apex-premium/
├── assets/           # CSS, JS, logos SVG
├── config/           # settings_schema + settings_data
├── layout/           # theme.liquid
├── locales/          # en + pt-PT
├── sections/         # secções OS 2.0
├── snippets/
├── templates/
├── demo/             # CSV, scripts, LOJA-PRONTA-5-MIN.md
├── shopify.theme.toml.example
└── README.md
```

## Funcionalidades

- Marketplace (tecnologia, informática, cozinha, casa)
- Modo escuro com toggle e `localStorage`
- Header sticky, mega menu, cart drawer
- Catálogo com filtros por tipo
- SEO: meta tags + schema
- Textos PT-PT por defeito

## Requisitos

- Plano Shopify com **Loja online**
- Temas **Online Store 2.0** (JSON templates)

## Documentação Shopify

https://shopify.dev/docs/storefronts/themes
