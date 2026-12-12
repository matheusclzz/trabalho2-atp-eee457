# Instalação do ATP no Windows

Requer Python 3.9 ou superior, sem dependências adicionais. Feche o ATPDraw antes
de executar. Use a conta do Windows que utilizará o programa: a configuração e a
associação dos arquivos são feitas para esse usuário.

Mantenha o script junto desta estrutura, com os arquivos já extraídos:

```text
ATP/
├── instalar_atp.py
├── ATPDraw/ATPDraw.exe
├── ATPDraw/ATPDraw.scl
├── solver/startup
├── solver/tpbigm.exe
├── solver/tpgigm.exe
├── PlotXY/PlotXY.exe
└── benchmarks_ATP/
```

No PowerShell, confira o plano e depois execute a instalação:

```powershell
cd C:\ATP
python .\instalar_atp.py --simular
python .\instalar_atp.py --abrir-padroes
```

O destino padrão é `C:\ATP`. Se os arquivos já estiverem nessa pasta, o script
configura a instalação existente. Para copiar o pacote para outro local ou
selecionar o solver maior:

```powershell
python .\instalar_atp.py --destino D:\ATP --solver gig --abrir-padroes
```

Também é possível informar `--origem "D:\Pacote ATP"`. Prefira um destino curto,
sem espaços ou acentos, por compatibilidade com o solver. É necessário ter
permissão de escrita no destino; o script não solicita elevação automaticamente.

O instalador copia as quatro pastas, preservando sua organização. Arquivos
existentes com conteúdo diferente recebem uma cópia `.bak-<data>-<id>` ao lado
antes da substituição; arquivos extras no destino são mantidos. O ZIP de
benchmarks não precisa ser copiado porque sua pasta já está extraída.

O script configura `%APPDATA%\ATPDraw\ATPDraw.ini`, preservando outras opções
existentes e fazendo backup antes de modificá-lo. Define a chamada direta a
`tpbigm.exe` (padrão) ou `tpgigm.exe`, o PlotXY, as bibliotecas e a pasta de
resultados `ATPDraw\ATP`. Os arquivos antigos `atb.bat` e `atg.bat` são preservados;
seus caminhos antigos não são utilizados. A variável `ATPDIR` é configurada no
ATPDraw, sem alterar o `PATH` ou as variáveis globais do Windows.

A extensão `.acp` é registrada em `HKEY_CURRENT_USER\Software\Classes`, com o
comando `"<destino>\ATPDraw\ATPDraw.exe" "%1"`, ícone e entrada em “Abrir com” e
“Aplicativos padrão”. No Windows 10/11, a escolha final do aplicativo padrão
pode exigir uma ação do usuário na interface do sistema. Selecione ATPDraw para
`.acp` nessa tela; `--abrir-padroes` abre a página ao concluir. O script não altera
nem remove a chave protegida `UserChoice`.

Após instalar, abra `ATPDraw\ATPDraw.exe` e confira a conexão em **ATP > ATP
Connection (F10)**. **F2** executa o solver e **F8** chama o PlotXY. A instalação
usa exclusivamente os executáveis fornecidos neste projeto.

Para executar os testes isolados, sem instalar aplicativos nem alterar o Registro:

```powershell
cd C:\ATP
python -B -m unittest -v test_instalar_atp.py
```
