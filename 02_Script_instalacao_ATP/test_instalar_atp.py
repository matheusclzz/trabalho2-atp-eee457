"""Testes isolados: nao instalam aplicativos nem alteram o Registro real."""

import configparser
import ctypes
import io
import os
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import MagicMock, patch

import instalar_atp as instalador


class InstalacaoTests(unittest.TestCase):
    def setUp(self):
        self.temporario = tempfile.TemporaryDirectory(prefix="teste-atp-")
        self.addCleanup(self.temporario.cleanup)
        self.raiz = Path(self.temporario.name).resolve()
        self.origem = self.raiz / "pacote"
        self.destino = self.raiz / "ATP instalado"
        self.appdata = self.raiz / "perfil"
        for nome in instalador.COMPONENTES:
            (self.origem / nome).mkdir(parents=True)
        for arquivo in (
            "ATPDraw/ATPDraw.exe", "ATPDraw/ATPDraw.scl", "solver/startup",
            "solver/tpbigm.exe", "solver/tpgigm.exe", "PlotXY/PlotXY.exe",
            "benchmarks_ATP/DC1.DAT", "ATPDraw/Projects/Exemplo.acp",
        ):
            destino = self.origem / arquivo
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_bytes(b"arquivo de teste: " + arquivo.encode())
        self.saida = io.StringIO()
        self.addCleanup(patch.stopall)
        patch("sys.stdout", self.saida).start()
        patch("sys.stderr", self.saida).start()

    def test_instalacao_copia_estrutura_configura_gig_e_associa_no_destino(self):
        # O fluxo completo usa arquivos temporarios; so os efeitos no Windows
        # (Registro/notificacao) sao substituidos por mocks.
        with patch.dict(os.environ, {"APPDATA": str(self.appdata)}), \
                patch.object(instalador, "associar_acp") as associar, \
                patch.object(instalador, "notificar_explorer") as notificar:
            codigo = instalador.main([
                "--origem", str(self.origem), "--destino", str(self.destino),
                "--solver", "gig",
            ])
        self.assertEqual(codigo, 0, self.saida.getvalue())
        for original in self.origem.rglob("*"):
            if original.is_file():
                self.assertEqual(
                    original.read_bytes(),
                    (self.destino / original.relative_to(self.origem)).read_bytes(),
                )
        ini = instalador.ler_ini(self.appdata / "ATPDraw/ATPDraw.ini")
        self.assertEqual(ini["Preferences"]["ATPCommand"], str(self.destino / "solver/tpgigm.exe"))
        self.assertEqual(ini["Preferences"]["PlotCommand"], str(self.destino / "PlotXY/PlotXY.exe"))
        self.assertTrue((self.destino / "ATPDraw/ATP").is_dir())
        associar.assert_called_once_with(self.destino / "ATPDraw/ATPDraw.exe")
        notificar.assert_called_once_with()

    def test_simulacao_realmente_nao_grava_nem_abre_configuracoes(self):
        with patch.dict(os.environ, {"APPDATA": str(self.appdata)}), \
                patch.object(instalador, "copiar_componentes") as copiar, \
                patch.object(instalador, "configurar_atpdraw") as configurar, \
                patch.object(instalador, "associar_acp") as associar, \
                patch.object(os, "startfile") as abrir:
            codigo = instalador.main([
                "--origem", str(self.origem), "--destino", str(self.destino),
                "--simular", "--abrir-padroes",
            ])
        self.assertEqual(codigo, 0)
        for mock in (copiar, configurar, associar, abrir):
            mock.assert_not_called()
        self.assertFalse(self.destino.exists())
        self.assertFalse(self.appdata.exists())

    def test_pacote_incompleto_falha_antes_de_qualquer_alteracao(self):
        (self.origem / "solver/tpbigm.exe").unlink()
        with patch.object(instalador, "copiar_componentes") as copiar, \
                patch.object(instalador, "associar_acp") as associar:
            codigo = instalador.main([
                "--origem", str(self.origem), "--destino", str(self.destino),
            ])
        self.assertEqual(codigo, 1)
        self.assertIn("tpbigm.exe", self.saida.getvalue())
        copiar.assert_not_called()
        associar.assert_not_called()

    def test_rejeita_destinos_sobrepostos_e_aceita_instalacao_no_local(self):
        for destino in (self.origem / "instalado", self.raiz):
            with self.assertRaisesRegex(ValueError, "pastas independentes"):
                instalador.validar_estrutura(self.origem, destino, "big")
        instalador.validar_estrutura(self.origem, self.origem, "big")
        with patch.object(instalador.shutil, "copytree") as copiar:
            instalador.copiar_componentes(self.origem, self.origem)
        copiar.assert_not_called()

    def test_reinstalacao_preserva_arquivos_extras_e_faz_backup_do_substituido(self):
        instalador.copiar_componentes(self.origem, self.destino)
        projeto = self.destino / "ATPDraw/Projects/Exemplo.acp"
        projeto.write_bytes(b"projeto editado pelo usuario")
        extra = projeto.with_name("MeuProjeto.acp")
        extra.write_bytes(b"projeto extra")
        instalador.copiar_componentes(self.origem, self.destino)
        backups = list(projeto.parent.glob("Exemplo.acp.bak-*"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_bytes(), b"projeto editado pelo usuario")
        self.assertEqual(extra.read_bytes(), b"projeto extra")
        instalador.copiar_componentes(self.origem, self.destino)
        self.assertEqual(len(list(projeto.parent.glob("Exemplo.acp.bak-*"))), 1)

    def test_ini_preserva_opcoes_e_caminhos_unicode_sem_duplicar_chaves(self):
        ini = self.appdata / "ATPDraw/ATPDraw.ini"
        ini.parent.mkdir(parents=True)
        anterior = (
            "[preferences]\nATPcommand=antigo.exe\nTextEditor=meu-editor.exe\n"
            "[Pessoal]\nTexto=100% configurado\n"
        ).encode("utf-8")
        ini.write_bytes(anterior)
        destino = self.raiz / "Instalacao com acento \u00e7"
        instalador.configurar_atpdraw(destino, "big", self.appdata)
        parser = instalador.ler_ini(ini)
        self.assertEqual(parser["preferences"]["TextEditor"], "meu-editor.exe")
        self.assertEqual(parser["Pessoal"]["Texto"], "100% configurado")
        self.assertEqual(parser["preferences"]["ATPcommand"], str(destino / "solver/tpbigm.exe"))
        self.assertNotIn("Preferences", parser.sections())
        self.assertEqual(len([k for k in parser["preferences"] if k.lower() == "atpcommand"]), 1)
        self.assertEqual(next(ini.parent.glob("ATPDraw.ini.bak-*")).read_bytes(), anterior)
        # Confere tambem a leitura nativa do Windows, usada por programas Delphi.
        if sys.platform == "win32":
            buffer = ctypes.create_unicode_buffer(4096)
            ctypes.windll.kernel32.GetPrivateProfileStringW(
                "Preferences", "ATPCommand", "", buffer, len(buffer), str(ini),
            )
            self.assertEqual(buffer.value, str(destino / "solver/tpbigm.exe"))
        instalador.configurar_atpdraw(destino, "big", self.appdata)
        self.assertEqual(len(list(ini.parent.glob("ATPDraw.ini.bak-*"))), 1)

    def test_ini_invalido_nao_e_substituido(self):
        ini = self.appdata / "ATPDraw/ATPDraw.ini"
        ini.parent.mkdir(parents=True)
        ini.write_bytes(b"isto nao e um arquivo ini")
        with self.assertRaises(configparser.Error):
            instalador.configurar_atpdraw(self.destino, "big", self.appdata)
        self.assertEqual(ini.read_bytes(), b"isto nao e um arquivo ini")

    def test_associacao_usa_hkcu_com_aspas_sem_modificar_userchoice(self):
        # Uma implementacao falsa de winreg coleta todas as escritas.
        registros = {}
        registro = MagicMock()
        registro.__enter__.side_effect = lambda: registro
        registro.chave = None

        def criar(hive, chave, reservado, acesso):
            self.assertEqual(hive, "HKCU")
            registro.chave = chave
            return registro

        def definir(handle, nome, reservado, tipo, valor):
            registros[(handle.chave, nome)] = (tipo, valor)

        winreg_falso = types.SimpleNamespace(
            HKEY_CURRENT_USER="HKCU", KEY_SET_VALUE=2, REG_SZ=1, REG_NONE=0,
            CreateKeyEx=criar, SetValueEx=definir,
        )
        executavel = self.destino / "ATPDraw/ATPDraw.exe"
        with patch.dict(sys.modules, {"winreg": winreg_falso}):
            instalador.associar_acp(executavel)
        comando = registros[(r"Software\Classes\ATPDraw.acp\shell\open\command", "")][1]
        self.assertEqual(comando, '"' + str(executavel) + '" "%1"')
        self.assertEqual(registros[(r"Software\Classes\.acp", "")][1], "ATPDraw.acp")
        self.assertIn((r"Software\RegisteredApplications", "ATPDraw"), registros)
        self.assertEqual(
            registros[(instalador.CAPABILITIES + r"\FileAssociations", ".acp")][1],
            "ATPDraw.acp",
        )
        self.assertFalse(any("userchoice" in chave.lower() for chave, _ in registros))


if __name__ == "__main__":
    unittest.main()
