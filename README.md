# FocusList — checklist flutuante para Windows

Aplicativo em **Python + PySide6 (Qt6)** que roda em segundo plano, com ícone na bandeja
(ícones ocultos do Windows) e um painel translúcido de checklist encostado na direita,
centralizado verticalmente.

## Como rodar

```bash
pip install -r requirements.txt
python main.py
```

O ícone aparece na bandeja. **Clique simples** abre as configurações,
**clique direito** abre o menu (mostrar/ocultar, desmarcar tudo, recentralizar, sair).

## O que dá para configurar

- Transparência (15% a 100%)
- Cor do fundo, do texto e de destaque
- Tamanho da fonte
- Modo minimizado (só o quadradinho + o ícone) ou expandido (ícone + título + descrição)
- Itens: ícone (emoji), título e descrição — adicionar, remover e reordenar

No modo minimizado, passar o mouse sobre o ícone mostra o título e a descrição.
O painel também pode ser arrastado com o mouse.

## Onde ficam as configurações

`%APPDATA%\FocusList\config.json` — é só um JSON, dá para editar na mão ou compartilhar.

## Estrutura (feita para manutenção fácil)

```
main.py                     # inicia o app
checklist_app/config.py     # ler/salvar o JSON e valores padrão
checklist_app/theme.py      # todo o CSS (QSS) do visual
checklist_app/overlay.py    # o painel translúcido da direita
checklist_app/settings.py   # a janela de configuração
checklist_app/tray.py       # ícone da bandeja + menu
```

Quer mudar cor/estilo? Mexa só em `theme.py`.
Quer mudar os itens padrão? Mexa em `DEFAULT_ITEMS` no `config.py`.

## Gerar o .exe com auto-py-to-exe

```bash
pip install auto-py-to-exe
auto-py-to-exe
```

Configuração recomendada:

- **Script Location**: `main.py`
- **Onefile**: One File
- **Console Window**: Window Based (hide the console)
- **Additional Files**: nada (o ícone é desenhado em código)
- Em *Advanced → --name*: `FocusList`

Ou direto pelo PyInstaller:

```bash
pyinstaller --noconfirm --onefile --windowed --name FocusList main.py
```

## Iniciar junto com o Windows (opcional)

Pressione `Win + R`, digite `shell:startup` e coloque um atalho do `FocusList.exe` lá.
