import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import UpgradeAppliance
import appliancehelper
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_itest,
    pytest.mark.itest_ssl,
    pytest.mark.SslServClientFin1
]
class SslServClientFin1(FlowsHelpers,TestCase):
    """
    VXOA-43703:Connect to server TG,Shutdown httpd server on server TG,run tests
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
        self.auto5spa_bvi0 = self.tb_para['SP1_APPIP']
        self.auto5spb_bvi0 = self.tb_para['SP2_APPIP']
        self.wanem = createWanemCliSession()
        self.wanem1_ip = self.drive_data['auto5wanem1_eth1'][0]
        self.spa_ip = self.drive_data['auto5spa'][0]
        self.spb_ip = self.drive_data['auto5spb'][0]

    def start_sslserver_test(self):
        self.tgb.execute("pkill sslserv")
        self.tgb.execute("/bin/rm -f /var/opt/sslprog/sout > /dev/null")
        self.tgb.execute("/var/opt/sslprog/sslserver.sh > /var/opt/sslprog/sout 2>&1 &")
        self.tgb.execute("sleep 1")
        self.tgb.execute("ps -ef|grep sslserv|grep -v grep")

    def start_sslclient_test(self,gen2ip):
        self.tga.execute("pkill sslclient")
        self.tgb.execute("/bin/rm -f /var/opt/sslprog/cout > /dev/null")
        self.tga.execute("/var/opt/sslprog/sslclient.sh %s > /var/opt/sslprog/cout 2>1& &" %(gen2ip))
        self.tga.execute("sleep 3")
        self.tga.execute("cat /var/opt/sslprog/cout")
        self.tgb.execute("cat /var/opt/sslprog/sout")

    def stop_sslclient_test(self):
        self.tga.execute("pkill sslclient")

    def stop_sslserv_test(self):
        self.tgb.execute("pkill sslserv")


    def test_SslServClientFin1(self):
        self.step.genStep("Connect to server TG")
        self.step.genStep("Shutdown httpd server on server TG")
        self.tgb.execute("apachectl stop")
        self.tgb.execute("sleep 2")

        self.step.genStep("setup_sslserver_test")
        self.tgb.execute("/bin/mkdir -p /var/opt/sslprog")
        self.tgb.execute("/bin/ls -ld /var/opt/sslprog")
        self.tgb.execute("/bin/cp -f /tools/bin/sslserv /var/opt/sslprog/")
        self.tgb.execute("/bin/cp -f /tools/files/sslprog/server.crt /var/opt/sslprog")
        self.tgb.execute("/bin/cp -f /tools/files/sslprog/server.key /var/opt/sslprog")
        self.tgb.execute("/bin/cp -f /tools/bin/sslserver.sh /var/opt/sslprog")
        self.tgb.execute("/bin/ls /var/opt/sslprog/sslserv /var/opt/sslprog/server.crt /var/opt/sslprog/server.key /var/opt/sslprog/sslserver.sh")

        self.step.genStep("setup_sslclient_test")
        self.tga.execute("/bin/mkdir -p /var/opt/sslprog")
        self.tga.execute("/bin/cp -f /tools/bin/sslclient /var/opt/sslprog/")
        self.tga.execute("/bin/cp -f /tools/files/sslprog/client_ca.crt /var/opt/sslprog")
        self.tga.execute("/bin/cp -f /tools/bin/sslclient.sh /var/opt/sslprog")
        self.tga.execute("/bin/ls /var/opt/sslprog/sslclient /var/opt/sslprog/client_ca.crt /var/opt/sslprog/server.key /var/opt/sslprog/sslclient.sh")
        gen2ip=self.tgb_address

        self.step.genStep("Pass 1")
        self.start_sslserver_test()
        self.start_sslclient_test(gen2ip)
        self.stop_sslclient_test()
        self.stop_sslserv_test()

        self.step.genStep("Pass 2")
        self.start_sslserver_test()
        self.start_sslclient_test(gen2ip)
        self.stop_sslclient_test()
        self.stop_sslserv_test()

        self.step.genStep("Pass 3")
        self.start_sslserver_test()
        self.start_sslclient_test(gen2ip)
        self.stop_sslclient_test()
        self.stop_sslserv_test()
        time.sleep(1)



    def tearDown(self):
        try:
            self.step.genStep("Restore changes.")
            closeWanemCliSession(self.wanem)
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
