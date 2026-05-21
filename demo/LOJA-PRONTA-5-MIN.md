# Loja marketplace — pronta em 5 minutos

Tema **apex-premium** / **apex-premium-v2** (tech, informática, cozinha, casa).

## 0. Clonar do GitHub

```bash
git clone https://github.com/STUKA003/apex-premium.git
cd apex-premium
brew install shopify-cli   # ou: npm i -g @shopify/cli @shopify/theme
shopify auth login --store 7finh9-nq.myshopify.com
cp shopify.theme.toml.example shopify.theme.toml
```

## 1. Publicar o tema

```bash
shopify theme push --store 7finh9-nq.myshopify.com --theme 201084272978 --allow-live
```

## 2. Coleções automáticas (tags)

```bash
cd demo
cp .env.example .env
python3 setup-categorias.py
```

| Coleção | Handle | Tag no produto |
|---------|--------|----------------|
| Tecnologia | `tecnologia` | `tecnologia` |
| Informática | `informatica` | `informatica` |
| Cozinha | `cozinha` | `cozinha` |
| Casa & utilidades | `casa` | `casa` |
| Novidades | `novidades` | `novidades` |

## 3. Checklist

- [ ] Tema publicado (ver `data-apex-build` no HTML da página)
- [ ] Nome da loja no Admin (logo texto se não carregares imagem)
- [ ] Coleções criadas
- [ ] Produtos com tags e canal **Loja online** activo
- [ ] Hard refresh (Cmd+Shift+R)
- [ ] Modo escuro: botão lua/sol no header — fundo escuro, texto claro

## 4. Personalizar

**Tema → Personalizar → Definições → Catálogo** — handles das coleções e tagline.

Logo: **Definições → Logo** ou ícone marketplace + nome da loja.

## 5. Cache da homepage

Se a homepage parecer antiga mas outras páginas estão bem: abre o **editor do tema** na homepage e clica **Guardar** uma vez (invalida cache).
