import json
from http.client import HTTPConnection
from io import BytesIO
from socket import MSG_PEEK, create_connection
from threading import Thread
from time import sleep
import unittest
from zipfile import ZipFile
from trazo.server import create_server
from trazo.skills import demo_spec, skill_files, package


class Privacy(unittest.TestCase):
    def test_sensitive_text_fields(self):
        for value in ["sk"+"-test"+"-A"*20, "access"+"_"+"token"+" = dato",
                      "contraseña"+" personal", "gh"+"p_"+"x"*24,
                      "abcde0123456"*3, "data\u200bprivate", "C:\\sample\\a",
                      "a"+"@b.test", "cookie"+"=sample"]:
            for key in ("text","key"):
                spec=demo_spec()
                spec["steps"][0][key]=value
                with self.assertRaises(ValueError) as error:
                    skill_files(spec)
                self.assertNotIn(value,str(error.exception))
            with self.assertRaises(ValueError):
                skill_files(dict(demo_spec(),goal=value))

    def test_export_whitelist(self):
        spec=demo_spec()
        spec.update(video="NEVER_INCLUDE",file="NEVER_INCLUDE")
        spec["steps"][0].update(path="NEVER_INCLUDE",clip="NEVER_INCLUDE")
        data=package(spec["slug"],skill_files(spec))
        with ZipFile(BytesIO(data)) as f:
            self.assertEqual({s.split("/",1)[1] for s in f.namelist()},
                {"SKILL.md","guia.md","teclado.md","scripts/replay.py","scripts/requirements.txt"})
            self.assertFalse(any(b"NEVER_INCLUDE" in f.read(n) for n in f.namelist()))

    def test_rejections_reach_the_client(self):
        # Closing with unread data made Windows drop the answer now and then.
        with create_server() as server:
            Thread(target=server.serve_forever,daemon=True).start()
            valid=(f"Origin: http://{server.host}\r\nX-Trazo: {server.token}\r\n"
                   "Content-Type: application/json\r\nContent-Length: 524289\r\n")
            try:
                for status,host,headers in [(403,"example.org","Content-Length: 4\r\n"),
                                            (400,server.host,valid),(400,server.host,valid+"Content-Length: 4\r\n")]:
                    with self.subTest(status=status), create_connection(server.server_address,timeout=4) as c:
                        c.sendall(f"POST /api/skill HTTP/1.1\r\nHost: {host}\r\n{headers}\r\n".encode())
                        c.recv(1,MSG_PEEK)  # The answer is out. The body arrives late.
                        sleep(.1)
                        c.sendall(b"{}  ")
                        sleep(.1)
                        self.assertEqual(c.recv(4096).split()[1],str(status).encode())
            finally:
                server.shutdown()

    def test_same_origin_restrictions(self):
        with create_server() as server:
            thread=Thread(target=server.serve_forever,daemon=True)
            thread.start()
            try:
                headers={"Content-Type":"application/json","X-Trazo":server.token,"Origin":"http://"+server.host}
                def ask(extra, path="/api/skill", spec=None):
                    c=HTTPConnection(server.host,timeout=4)
                    c.request("POST",path,json.dumps(spec or demo_spec()),headers={**headers,**extra})
                    response=c.getresponse()
                    result=response.status,response.read()
                    c.close()
                    return result
                for bad in [{"Origin":"https://example.org"},{"X-Trazo":""},{"Host":"example.org"},{"Content-Type":"text/plain"}]:
                    self.assertEqual(ask(bad)[0],403)
                self.assertEqual(ask({})[0],200)
                status,body=ask({},spec=dict(demo_spec(),goal="clave"+"=private_example"))
                self.assertEqual(status,400)
                self.assertNotIn(b"private_example",body)
                c=HTTPConnection(server.host,timeout=4)
                c.request("GET","/../.git/config")
                self.assertEqual(c.getresponse().status,404)
                c.close()
            finally:
                server.shutdown()
                thread.join()
