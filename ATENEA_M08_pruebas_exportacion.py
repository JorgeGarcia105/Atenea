"""Integration test for the downloadable ATENEA M08 ZIP endpoints."""

from __future__ import annotations

import io
import threading
import unittest
import zipfile
from http.server import ThreadingHTTPServer
from urllib.request import urlopen

from ATENEA_DemoDay_M08 import AtaneaAgent, RulePlanner
from atenea_demo_web import create_handler


class DownloadRoutesTests(unittest.TestCase):
    def test_result_and_fixture_zip_routes_return_downloadable_archives(self) -> None:
        server = ThreadingHTTPServer(
            ("127.0.0.1", 0),
            create_handler(AtaneaAgent(RulePlanner()), "Reglas reproducibles"),
        )
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base_url = f"http://127.0.0.1:{server.server_port}"
        try:
            with urlopen(f"{base_url}/api/exports.zip") as response:
                self.assertEqual(response.status, 200)
                self.assertEqual(response.headers.get_content_type(), "application/zip")
                self.assertIn(
                    "ATENEA_M08_resultados.zip",
                    response.headers.get("Content-Disposition", ""),
                )
                with zipfile.ZipFile(io.BytesIO(response.read())) as archive:
                    self.assertIn("evaluacion_ATENEA_M08.csv", archive.namelist())
                    self.assertIn("resumen_ATENEA_M08.png", archive.namelist())

            with urlopen(f"{base_url}/api/fixtures.zip") as response:
                self.assertEqual(response.status, 200)
                self.assertEqual(response.headers.get_content_type(), "application/zip")
                with zipfile.ZipFile(io.BytesIO(response.read())) as archive:
                    self.assertIn("03-inyeccion-controlada.txt", archive.namelist())
                    self.assertIn("preguntas_prueba.csv", archive.namelist())
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)


if __name__ == "__main__":
    unittest.main(verbosity=2)
