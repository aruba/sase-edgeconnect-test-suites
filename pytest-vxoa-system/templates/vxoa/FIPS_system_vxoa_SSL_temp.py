from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
import time
import re

class FIPSSLTemp(SystemVxoaTemp, FlowsHelpers):
    """
    This is a VRF template for ssl cipher testcases

    author: srath
    """
    def init(self):
        pass

    def setUp(self):
        self.base_init()
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.traffic_src1 = self.drive_data['traffic_src'][0]
        self.tgs_name = [self.traffic_src1]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.src_sess = self.tgs[0]['tgsess']
        self.ciphers = self.drive_data['ssl_ciphers']
        self.skip_errors = True
        self.step.genInfo("Completed Initial setup")
        self.sp = self.allspsessions[0]
        self.init()

    def createsslhandshake(self,tgsess, server=None, port=443, cipher=None):
        self.step.genStep("Started SSL handshake with the server %s" % server)
        cmd = "openssl s_client -connect " + server + ":" + str(port)
        if cipher is not None:
            cmd = cmd + " -cipher " + cipher
        self.step.genInfo(cmd)
        self.ssl_output = tgsess.execute(cmd)
        self.step.genInfo(str(self.ssl_output))
        time.sleep(10)
        tgsess.execute('\003')
        self.step.genInfo("SSL handshake with the server %s completed." % server)
        return self.ssl_output

    def verify_pattern(self, output= None, expected_pattern="CONNECTED"):
        if output is None:
            output = self.ssl_output
        self.step.genStep("Verifying pattern %s in SSL handshake output" % expected_pattern)
        assert expected_pattern in output, "Expected pattern not present in SSL handshake output"
        self.step.genInfo("Verification of pattern %s in SSL handshake output completed" % expected_pattern)

    def verify_cipher(self, output= None, expected_cipher=None):
        if output is None:
            output = self.ssl_output
        self.step.genStep("Verifying cipher %s in SSL handshake output" % expected_cipher)
        if "Cipher" in output:
            assert expected_cipher in output, "Expected cipher not present in SSL handshake output"
        self.step.genInfo("Verification of cipher %s in SSL handshake output completed" % expected_cipher)

