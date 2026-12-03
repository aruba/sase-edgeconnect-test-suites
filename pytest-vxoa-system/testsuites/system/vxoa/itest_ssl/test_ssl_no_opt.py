import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import UpgradeAppliance
import appliancehelper
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_itest,
    pytest.mark.itest_ssl,
    pytest.mark.SslNoOpt
]
class SslNoOpt(FlowsHelpers,TestCase):
    """
    VXOA-43699:Make sure the httpd server is stopped,log in spa,spb.Force SSL traffic to
    go to the proxy,but it won't be optimized.Create tunnel and wait for it to come up.
    Run tests for versions and ciphers.Run tests for ciphers that are only supported on
    TLS1.2,Run tests for ciphers that use Diffie Hellman.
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
        self.tga_address=self.tgs[0]['mgmt_addr']
        self.tgb_address=self.tgs[1]['mgmt_addr']
        self.auto5spa_bvi0 = self.tb_para['SP1_APPIP']
        self.auto5spb_bvi0 = self.tb_para['SP2_APPIP']
        self.wanem = createWanemCliSession()
        self.wanem1_ip = self.drive_data['auto5wanem1_eth1'][0]
        self.spa_ip = self.drive_data['auto5spa'][0]
        self.spb_ip = self.drive_data['auto5spb'][0]
        self.auto5tgb_eth1 = self.tb_para['TG2_DPIP']
        self.ntpserver=self.drive_data['ntpserver'][0]

    def dump_flows(self):
        self.spsessions[0].execute("tunbug 722")
        self.spsessions[0].execute("tunbug 723")
        self.spsessions[1].execute("tunbug 722")
        self.spsessions[1].execute("tunbug 723")

    def dump_stats(self):
        self.spsessions[0].execute("tunbug hx")
        self.spsessions[1].execute("tunbug hx")

    def wtest(self,version,cipher,expect):
        SSL_CONN="/tools/bin/ssl_conn"
        self.dump_stats()
        self.step.genStep("Start server and give it a chance to get going")
        self.tgb.execute("%s -s version=%s cipher=%s > /dev/null &"%(SSL_CONN,version,cipher))
        time.sleep(2)

        self.step.genStep("Start client and give it a chance to get going")
        self.tga.execute("%s -c %s > /dev/null &"%(SSL_CONN,self.auto5tgb_eth1))
        time.sleep(2)

        self.step.genStep("Start a flow")
        output_flow=self.tga.execute("%s connect id=a version=%s cipher=%s"%(SSL_CONN,version,cipher))
        time.sleep(2)

        self.step.genStep("Send some data on the flow")
        self.tga.execute("%s status id=a"%(SSL_CONN))
        time.sleep(2)

        self.step.genStep("Send a heartbeat to test the extension")
        self.tga.execute("%s heartbeat id=a" % (SSL_CONN))
        time.sleep(2)

        if expect=="pass":
            self.spsessions[0].execute("show active-flows")
            self.spsessions[1].execute("show active-flows")
        else:
            self.spsessions[0].execute("show active-flows")
            self.spsessions[1].execute("show active-flows")

        self.dump_flows()
        self.dump_stats()

    def wtest_no_accel(self,version,cipher):
        self.wtest(version,cipher,'fail')

    def wtest_accel(self,version,cipher):
        self.wtest(version,cipher,'pass')


    def test_SslNoOpt(self):
        self.step.genStep("Make sure the httpd server is stopped")
        self.tga.execute("service httpd stop")
        self.tgb.execute("service httpd stop")

        self.step.genStep("Force SSL traffic to go to the proxy,but it won't be optimized")
        self.spsessions[0].execute("_spsexec mdreq action /cn/sslpd/actions/add_domains domains string nomatch")
        self.spsessions[1].execute("_spsexec mdreq action /cn/sslpd/actions/add_domains domains string nomatch")
        self.step.genStep("Create tunnel and wait for it to come up")
        self.spsessions[0].execute("interface tunnel t0 create %s %s 32 auto gre" % (self.auto5spa_bvi0, self.auto5spb_bvi0))
        self.spsessions[1].execute("interface tunnel t0 create %s %s 32 auto gre" % (self.auto5spb_bvi0, self.auto5spa_bvi0))
        self.spsessions[0].execute("interface tunnel t0 ipsec enable")
        self.spsessions[1].execute("interface tunnel t0 ipsec enable")
        self.spsessions[0].execute("interface tunnel t0 admin up")
        self.spsessions[1].execute("interface tunnel t0 admin up")

        self.spsessions[0].execute("show interface tunnel t0 brief")
        self.spsessions[1].execute("show interface tunnel t0 brief")
        self.step.genStep("Run tests for versions and ciphers")
        for version in ['3','t10','t11','t12']:
            for cipher in ['DES-CBC3-SHA','RC4-MD5','RC4-SHA','AES128-SHA','AES256-SHA','IDEA']:
                self.wtest_no_accel(version,cipher)

        self.step.genStep("Run tests for ciphers that are only supported on TLS1.2")
        for cipher in ['AES128-SHA256','AES256-SHA256']:
            self.wtest_no_accel('t12',cipher)

        self.step.genStep("Run tests for ciphers that use Diffie Hellman")
        for cipher in ['DHE-RSA-AES128-SHA','DHE-RSA-AES256-SHA','DHE-RSA-AES128-SHA256','DHE-RSA-AES256-SHA256']:
            self.wtest_no_accel('t12',cipher)

        self.step.genStep("Run tests for ciphers that use Elliptic Curve Diffie Hellman")
        cipher_list=['ECDHE-RSA-RC4-SHA','ECDHE-RSA-DES-CBC3-SHA','ECDHE-RSA-AES128-SHA','ECDHE-RSA-AES128-SHA256','ECDHE-RSA-AES256-SHA','ECDHE-RSA-AES256-SHA384']
        for cipher in cipher_list:
            self.wtest_no_accel('t12',cipher)
        time.sleep(1)


    def tearDown(self):
        try:
            self.step.genStep("Restore changes.")
            deleteTunnel(self.spsessions)
            closeWanemCliSession(self.wanem)
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
