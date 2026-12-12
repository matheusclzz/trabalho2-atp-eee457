#!/usr/bin/env python3
"""Instala/configura o pacote ATP deste projeto no Windows (Python 3.9+).

Usa somente a biblioteca padrao. Execute --simular para conferir o plano
sem copiar arquivos, alterar o Registro ou gravar configuracoes.
"""

from __future__ import annotations

import argparse
import codecs
import configparser
import ctypes
import filecmp
import io
import os
from pathlib import Path
import shutil
import sys
from datetime import datetime
from urllib.parse import quote
from uuid import uuid4


COMPONENTES = ("ATPDraw", "solver", "PlotXY", "benchmarks_ATP")
SOLVERS = {"big": "tpbigm.exe", "gig": "tpgigm.exe"}
PROG_ID = "ATPDraw.acp"
CAPABILITIES = r"Software\ATPDraw\Capabilities"
DEFAULT_APPS_URI = "ms-settings:defaultapps?registeredAppUser=" + quote("ATPDraw")


def caminho(valor: str) -> Path:
    return Path(os.path.expandvars(valor)).expanduser().resolve()


def validar_estrutura(origem: Path, destino: Path, solver: str) -> None:
    faltantes = [nome + "/" for nome in COMPONENTES if not (origem / nome).is_dir()]
    obrigatorios = (
        Path("ATPDraw/ATPDraw.exe"),
        Path("ATPDraw/ATPDraw.scl"),
        Path("solver/startup"),
        Path("solver") / SOLVERS[solver],
        Path("PlotXY/PlotXY.exe"),
    )
    faltantes.extend(str(p) for p in obrigatorios if not (origem / p).is_file())
    if faltantes:
        raise ValueError("Pacote ATP incompleto na origem. Faltam: " + ", ".join(faltantes))
    if origem != destino and (
        origem in destino.parents or destino in origem.parents
    ):
        raise ValueError(
            "Origem e destino devem ser iguais ou pastas independentes, "
            "sem uma estar dentro da outra."
        )
    if destino.exists() and not destino.is_dir():
        raise ValueError("O destino existe e nao e uma pasta: " + str(destino))


def criar_backup(arquivo: Path) -> Path:
    identificador = datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + uuid4().hex[:8]
    backup = arquivo.with_name(arquivo.name + ".bak-" + identificador)
    shutil.copy2(arquivo, backup)
    print("  Backup:", backup)
    return backup


def copiar_arquivo(origem: str, destino: str) -> str:
    """Guarda uma copia de cada arquivo diferente antes de substitui-lo."""
    arquivo = Path(destino)
    if arquivo.is_file():
        # Nao usar o cache de filecmp em reinstalacoes no mesmo processo.
        filecmp.clear_cache()
        if filecmp.cmp(origem, destino, shallow=False):
            return str(arquivo)
        criar_backup(arquivo)
    return shutil.copy2(origem, destino)


def copiar_componentes(origem: Path, destino: Path) -> None:
    if origem == destino:
        print("Os arquivos ja estao no destino; configurando a instalacao existente.")
        return
    for nome in COMPONENTES:
        print("Copiando", nome + "...")
        shutil.copytree(
            origem / nome, destino / nome,
            dirs_exist_ok=True, copy_function=copiar_arquivo,
        )


def ler_ini(arquivo: Path) -> configparser.ConfigParser:
    parser = configparser.ConfigParser(interpolation=None, strict=False)
    parser.optionxform = str
    if arquivo.exists():
        dados = arquivo.read_bytes()
        if dados.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
            texto = dados.decode("utf-16")
        else:
            try:
                texto = dados.decode("utf-8-sig")
            except UnicodeDecodeError:
                texto = dados.decode("mbcs" if sys.platform == "win32" else "cp1252")
        parser.read_string(texto)
    return parser


def atualizar_secao(parser: configparser.ConfigParser, nome: str, valores: dict) -> None:
    secao = next((s for s in parser.sections() if s.casefold() == nome.casefold()), nome)
    if not parser.has_section(secao):
        parser.add_section(secao)
    for chave, valor in valores.items():
        # INIs do Windows ignoram maiusculas/minusculas, ao contrario das secoes
        # de ConfigParser. Mantem a grafia das opcoes ja existentes.
        existente = next(
            (c for c in parser[secao] if c.casefold() == chave.casefold()), chave
        )
        parser.set(secao, existente, str(valor))


def configurar_atpdraw(destino: Path, solver: str, pasta_appdata: Path) -> Path:
    draw = destino / "ATPDraw"
    diretorios = {
        "Projects": draw / "Projects",
        "ATP": draw / "ATP",
        "UserSpecified": draw / "usp",
        "Help": draw / "Hlp",
        "Models": draw / "Mod",
        "LineCables": draw / "LCC",
        "Bctran": draw / "Bct",
        "Plugins": draw / "Plugins",
        "Groups": draw / "Grp",
        "Web": draw / "Web",
    }
    for pasta in diretorios.values():
        pasta.mkdir(parents=True, exist_ok=True)

    ini = pasta_appdata / "ATPDraw" / "ATPDraw.ini"
    parser = ler_ini(ini)
    atualizar_secao(parser, "ATPDraw", {"SaveOnExit": "On"})
    # ATPDraw 7.7 chama o solver diretamente e define ATPDIR para o processo.
    # Nao usa atb.bat/atg.bat, cujos caminhos pertencem a outras instalacoes.
    atualizar_secao(parser, "Preferences", {
        "ATPCommand": str(destino / "solver" / SOLVERS[solver]),
        "PlotCommand": str(destino / "PlotXY" / "PlotXY.exe"),
        "ATPDIR": str(destino / "solver") + "\\",
        "ATPDirSameAsSolver": "On",
        "ATPLIS2Screen": "Off",
        "runATPhidden": "Off",
        "CaptureATPprintout": "On",
        "captureATPoutput": "On",
        "ProcessPerCore": "1",
    })
    atualizar_secao(parser, "Directories", {
        **{k: str(v) + "\\" for k, v in diretorios.items()},
        "ResInPrj": "Off",
    })
    buffer = io.StringIO()
    parser.write(buffer, space_around_delimiters=False)
    # BOM UTF-16 e compativel com INIs Unicode do Windows e caminhos acentuados.
    dados = buffer.getvalue().replace("\n", "\r\n").encode("utf-16")
    if not ini.exists() or ini.read_bytes() != dados:
        ini.parent.mkdir(parents=True, exist_ok=True)
        if ini.exists():
            criar_backup(ini)
        ini.write_bytes(dados)
    print("Configuracao do ATPDraw:", ini)
    return ini


def associar_acp(executavel: Path) -> None:
    """Registra .acp para o usuario atual, sem editar a chave UserChoice."""
    import winreg

    def gravar(chave: str, nome: str, valor, tipo=winreg.REG_SZ) -> None:
        with winreg.CreateKeyEx(
            winreg.HKEY_CURRENT_USER, chave, 0, winreg.KEY_SET_VALUE
        ) as registro:
            winreg.SetValueEx(registro, nome, 0, tipo, valor)

    classes = "Software\\Classes\\"
    comando = '"' + str(executavel) + '" "%1"'
    icone = '"' + str(executavel) + '",0'
    gravar(classes + ".acp", "", PROG_ID)
    gravar(classes + r".acp\OpenWithProgids", PROG_ID, b"", winreg.REG_NONE)
    gravar(classes + PROG_ID, "", "Projeto ATPDraw")
    gravar(classes + PROG_ID + r"\DefaultIcon", "", icone)
    gravar(classes + PROG_ID + r"\shell", "", "open")
    gravar(classes + PROG_ID + r"\shell\open\command", "", comando)
    app = classes + r"Applications\ATPDraw.exe"
    gravar(app, "FriendlyAppName", "ATPDraw")
    gravar(app + r"\SupportedTypes", ".acp", "")
    gravar(app + r"\shell\open\command", "", comando)
    gravar(CAPABILITIES, "ApplicationName", "ATPDraw")
    gravar(CAPABILITIES, "ApplicationDescription", "Editor de projetos ATP (.acp)")
    gravar(CAPABILITIES, "ApplicationIcon", icone)
    gravar(CAPABILITIES + r"\FileAssociations", ".acp", PROG_ID)
    gravar(r"Software\RegisteredApplications", "ATPDraw", CAPABILITIES)
    gravar(
        r"Software\Microsoft\Windows\CurrentVersion\App Paths\ATPDraw.exe",
        "", str(executavel),
    )
    print("Associacao .acp registrada para o usuario atual.")


def notificar_explorer() -> None:
    from ctypes import wintypes

    notificar = ctypes.windll.shell32.SHChangeNotify
    notificar.argtypes = [ctypes.c_long, wintypes.UINT, ctypes.c_void_p, ctypes.c_void_p]
    notificar.restype = None
    notificar(0x08000000, 0, None, None)  # SHCNE_ASSOCCHANGED / SHCNF_IDLIST


def argumentos(argv=None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Instala ATPDraw, solver ATP, PlotXY e benchmarks no Windows.",
        epilog="Feche o ATPDraw antes de instalar. Nenhum pacote pip e necessario.",
    )
    parser.add_argument(
        "--origem", type=caminho, default=Path(__file__).resolve().parent,
        help="Pasta contendo ATPDraw, solver, PlotXY e benchmarks_ATP (padrao: pasta do script).",
    )
    parser.add_argument(
        "--destino", type=caminho, default=caminho(r"C:\ATP"),
        help=r"Pasta de instalacao (padrao: C:\ATP).",
    )
    parser.add_argument("--solver", choices=SOLVERS, default="big", help="big (padrao) ou gig.")
    parser.add_argument("--simular", action="store_true", help="Mostra o plano sem alterar nada.")
    parser.add_argument(
        "--abrir-padroes", action="store_true",
        help="Abre Aplicativos padrao ao terminar, para confirmar o ATPDraw para .acp.",
    )
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = argumentos(argv)
    try:
        if sys.platform != "win32":
            raise ValueError("Este instalador deve ser executado no Windows.")
        validar_estrutura(args.origem, args.destino, args.solver)
        appdata = os.environ.get("APPDATA")
        if not appdata:
            raise ValueError("A variavel APPDATA nao esta definida para o usuario atual.")

        print("Origem:", args.origem)
        print("Destino:", args.destino)
        print("Solver:", SOLVERS[args.solver])
        if args.simular:
            print("SIMULACAO: nenhuma alteracao sera feita.")
            print("Componentes:", ", ".join(COMPONENTES))
            print("INI:", Path(appdata) / "ATPDraw" / "ATPDraw.ini")
            print("Resultados:", args.destino / "ATPDraw" / "ATP")
            print("Registro: HKCU\\Software\\Classes\\.acp ->", PROG_ID)
            print("Abrir:", '"' + str(args.destino / "ATPDraw" / "ATPDraw.exe") + '" "%1"')
            if args.abrir_padroes:
                print("Abriria:", DEFAULT_APPS_URI)
            return 0

        copiar_componentes(args.origem, args.destino)
        configurar_atpdraw(args.destino, args.solver, Path(appdata))
        associar_acp(args.destino / "ATPDraw" / "ATPDraw.exe")
        notificar_explorer()
        print("Instalacao concluida. Abra:", args.destino / "ATPDraw" / "ATPDraw.exe")
        print(
            "Se o Windows pedir um aplicativo para .acp ou mantiver outro padrao, "
            "selecione ATPDraw em Configuracoes > Aplicativos > Aplicativos padrao."
        )
        if args.abrir_padroes:
            try:
                os.startfile(DEFAULT_APPS_URI)
            except OSError as erro:
                print("Nao foi possivel abrir Aplicativos padrao:", erro, file=sys.stderr)
        return 0
    except PermissionError as erro:
        print(
            "ERRO: sem permissao para gravar em " + str(erro.filename or "um dos destinos")
            + ". Use --destino com uma pasta gravavel e execute como o usuario que usara o ATP.",
            file=sys.stderr,
        )
    except (OSError, ValueError, configparser.Error, UnicodeError, shutil.Error) as erro:
        print("ERRO:", erro, file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
