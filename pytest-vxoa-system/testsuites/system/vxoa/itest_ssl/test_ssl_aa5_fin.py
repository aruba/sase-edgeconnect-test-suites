import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import UpgradeAppliance
import appliancehelper
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_itest,
    pytest.mark.itest_ssl,
    pytest.mark.SslFin
]
class SslFin(FlowsHelpers,TestCase):
    """
    VXOA-43696:Test bidirectional SSL traffic on a non-https port.Verify that early FIN is handled
    correctly(data continues to flow in the non-FIN direction).Set up server and client,run test
    a few times.
    author: wwei

    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tgs = createAllTgInfos()
        self.tga = self.tgs[0]['tgsess']  # Traffic Generator A
        self.tgb = self.tgs[1]['tgsess']  # Traffic Generator B
        self.tga_address = self.tgs[0]['mgmt_addr']
        self.tgb_address = self.tgs[1]['mgmt_addr']
        self.wanem=createWanemCliSession()
        self.spsession_cli_shell_0=ApplianceSession(self.sps[0])
        self.spsession_cli_shell_1=ApplianceSession(self.sps[1])

    def test_SslFin(self):
        self.step.genStep("Set up server and client")
        self.step.genStep("Create a temporary work directory,generate key and cert,copy to httpd directory")
        applianceCliToShell(self.spsession_cli_shell_1)
        self.spsession_cli_shell_1.execute("/bin/rm -rf ssl_fin_test")
        self.spsession_cli_shell_1.execute("mkdir ssl_fin_test")
        self.spsession_cli_shell_1.execute("cd ssl_fin_test")
        self.spsession_cli_shell_1.execute("/tools/bin/sslfin_key.sh")
        self.spsession_cli_shell_1.execute("/bin/cp sslfin_ca.crt sslfin_server.crt sslfin_server.key /var/www/html")
        applianceShellToCli(self.spsession_cli_shell_1)

        self.step.genStep("Create a temporary work directory,download ca certificate.")
        applianceCliToShell(self.spsession_cli_shell_0)
        self.spsession_cli_shell_0.execute("/bin/rm -rf ssl_fin_test")
        self.spsession_cli_shell_0.execute("mkdir ssl_fin_test")
        self.spsession_cli_shell_0.execute("cd ssl_fin_test")
        self.spsession_cli_shell_0.execute("/usr/bin/wget -t -l 1 http://%s/sslfin_ca.crt"%(self.tgb_address))
        applianceShellToCli(self.spsession_cli_shell_0)

        self.step.genStep("Download server key and certificate")
        #sp_login -session root $sp
        applianceCliToShell(self.spsession_cli_shell_0)
        self.spsession_cli_shell_0.execute("/bin/rm -rf /tmp/sslifin_test")
        self.spsession_cli_shell_0.execute("mkdir -p /tmp/sslifin_test")
        self.spsession_cli_shell_0.execute("/usr/bin/wget -t 1 -P /tmp/sslfin_test --bind=$laddr http://$raddr/sslfin_server.crt")
        self.spsession_cli_shell_0.execute("/usr/bin/wget -t 1 -P /tmp/sslfin_test --bing=$laddr http://$raddr/sslfin_server.key")
        self.step.genStep("Install server key and certificate,create opt policy for SSL on port 5000")
        # sp_login -session sess $sp
        self.spsession_cli_shell_0.execute("ssl host-certificate install cert-file /tmp/sslfin_test/sslfin_server.crt key-file /tmp/sslfin_test/sslfin_server.key")
        self.spsession_cli_shell_0.execute("opt-map map1 5000 match protocol tcp any any 5000 any")
        self.spsession_cli_shell_0.execute("opt-map map1 5000 set protocol-specific ssl network-memory balanced payload enable header enable tcp enable")
        self.spsession_cli_shell_0.execute("opt-map map1 5001 match protocol tcp any any 5000 any")
        self.spsession_cli_shell_0.execute("opt-map map1 5001 set protocol-specific ssl network-memory balanced payload enable header enable tcp enable")
        applianceShellToCli(self.spsession_cli_shell_0)

        self.step.genStep("Download server key and certificate")
        # sp_login -session root $sp
        applianceCliToShell(self.spsession_cli_shell_1)
        self.spsession_cli_shell_1.execute("/bin/rm -rf /tmp/sslifin_test")
        self.spsession_cli_shell_1.execute("mkdir -p /tmp/sslifin_test")
        self.spsession_cli_shell_1.execute("/usr/bin/wget -t 1 -P /tmp/sslfin_test --bind=$laddr http://$raddr/sslfin_server.crt")
        self.spsession_cli_shell_1.execute("/usr/bin/wget -t 1 -P /tmp/sslfin_test --bing=$laddr http://$raddr/sslfin_server.key")
        self.step.genStep("Install server key and certificate,create opt policy for SSL on port 5000")
        # sp_login -session sess $sp
        self.spsession_cli_shell_1.execute("ssl host-certificate install cert-file /tmp/sslfin_test/sslfin_server.crt key-file /tmp/sslfin_test/sslfin_server.key")
        self.spsession_cli_shell_1.execute("opt-map map1 5000 match protocol tcp any any 5000 any")
        self.spsession_cli_shell_1.execute("opt-map map1 5000 set protocol-specific ssl network-memory balanced payload enable header enable tcp enable")
        self.spsession_cli_shell_1.execute("opt-map map1 5001 match protocol tcp any any 5000 any")
        self.spsession_cli_shell_1.execute("opt-map map1 5001 set protocol-specific ssl network-memory balanced payload enable header enable tcp enable")
        applianceShellToCli(self.spsession_cli_shell_1)

        self.step.genStep("Run test a few times")
        self.step.genStep("Run server and client,both exit when done")
        applianceCliToShell(self.spsession_cli_shell_0)
        applianceCliToShell(self.spsession_cli_shell_1)
        output=self.spsession_cli_shell_1.execute("/tools/bin/sslfin -s 5000")
        time.sleep(2)
        output2=self.spsession_cli_shell_0.execute("/tools/bin/sslfin -c ${server} 5000")
        time.sleep(1)



    def tearDown(self):
        try:
            self.step.genStep("Restore changes.")
            closeWanemCliSession(self.wanem)
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
