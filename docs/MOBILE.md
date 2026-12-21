# Celular

Demo responsiva de 320 a 1920 px, alvo de toque de 44px, nenhuma ação
essencial dependente de hover, número extremo quebra linha sem estourar
o cartão e rolagem até o fim sem tela vazia. Verificação em
`scripts/qa_visual.py` com capturas mobile, tablet e desktop.

PWA instalável e share_target N/A justificados: o produto é a API com
núcleo de cálculo e a demo é a vitrine conferível dele. Instalar a
demo como app offline arriscaria calcular com regra vencida sem o
frescor de 30 dias reprovar na cara de quem usa, e receber texto
compartilhado de terceiro como entrada forjaria valor e horário com
cara de conferência. Quem integra usa a API ou a CLI, com o mesmo
núcleo e a mesma fonte.
