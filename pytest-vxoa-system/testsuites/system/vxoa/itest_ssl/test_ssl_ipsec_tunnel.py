import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import UpgradeAppliance
import appliancehelper
import re
import lab_credentials

pytestmark = [
    pytest.mark.systemtest_vxoa_itest,
    pytest.mark.itest_ssl,
    pytest.mark.SslIpsecTunnel
]
class SslIpsecTunnel(FlowsHelpers,TestCase):
    """
    VXOA-43698:Generate certificate and private key file,Copy certificate and key to
    each appliance,Make sure the httpd server is stopped,Log in spa,spb.Install certificate
    and key,create tunnel,and wait for it to come up.Verify no tunnel.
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
        self.auto5tga_address = self.drive_data['auto5tga_address'][0]
        self.spsession_cli_shell_0 = ApplianceSession(self.sps[0])
        self.spsession_cli_shell_1 = ApplianceSession(self.sps[1])


    def dump_flows(self):
        self.spsessions[0].execute("tunbug 722")
        self.spsessions[0].execute("tunbug 723")
        self.spsessions[1].execute("tunbug 722")
        self.spsessions[1].execute("tunbug 723")

    def dump_stats(self):
        self.spsessions[0].execute("tunbug hx")
        self.spsessions[1].execute("tunbug hx")

    def wtest(self,expect):
        SSL_CONN="/tools/bin/ssl_conn"
        self.dump_stats()
        self.step.genStep("Start server and give it a chance to get going")
        self.tgb.execute("%s -s > /dev/null &"%(SSL_CONN))
        time.sleep(2)

        self.step.genStep("Start client and give it a chance to get going")
        self.tga.execute("%s -c %s > /dev/null &"%(SSL_CONN,self.auto5tgb_eth1))
        time.sleep(2)

        self.step.genStep("Start a flow")
        output_flow=self.tga.execute("%s connect id=a"%(SSL_CONN))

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

    def wtest_no_accel(self):
        self.wtest('fail')

    def wtest_accel(self):
        self.wtest('pass')


    def test_SslIpsecTunnel(self):
        SSL_CONN="/tools/bin/ssl_conn"
        deleteTunnel(self.spsessions)
        self.step.genStep("Generate certificate and private key file")
        self.tga.execute("%s sslcert > /tmp/ssl_conn.crt"%(SSL_CONN))
        self.tgb.execute("%s sslkey > /tmp/ssl_conn.key"%(SSL_CONN))

        self.step.genStep("Copy certificate and key to each appliance")
        applianceCliToShell(self.spsession_cli_shell_0)
        applianceCliToShell(self.spsession_cli_shell_1)
        self.spsession_cli_shell_0.execute("scp root@%s:/tmp/ssl_conn.crt /tmp"%(self.auto5tga_address))
        self.spsession_cli_shell_0.execute(lab_credentials.get('root_password'))
        self.spsession_cli_shell_0.execute("scp root@%s:/tmp/ssl_conn.key /tmp"%(self.auto5tga_address))
        self.spsession_cli_shell_0.execute(lab_credentials.get('root_password'))
        self.spsession_cli_shell_1.execute("scp root@%s:/tmp/ssl_conn.crt /tmp"%(self.auto5tga_address))
        self.spsession_cli_shell_1.execute(lab_credentials.get('root_password'))
        self.spsession_cli_shell_1.execute("scp root@%s:/tmp/ssl_conn.key /tmp"%(self.auto5tga_address))
        self.spsession_cli_shell_1.execute(lab_credentials.get('root_password'))
        applianceShellToCli(self.spsession_cli_shell_0)
        applianceShellToCli(self.spsession_cli_shell_1)

        self.step.genStep("Make sure the httpd server is stopped")
        self.tga.execute("service httpd stop")
        self.tgb.execute("service httpd stop")

        self.step.genStep("Install certificate and key,create tunnel,and wait for it to come up")
        self.spsessions[0].execute("ssl host-certificate install cert-file /tmp/ssl_conn.crt key-file /tmp/ssl_conn.key")
        self.spsessions[1].execute("ssl host-certificate install cert-file /tmp/ssl_conn.crt key-file /tmp/ssl_conn.key")

        self.step.genStep("Verify no acceleration with no tunnel")
        self.wtest_no_accel()

        self.step.genStep("Verify no acceleration with non-IPSEC tunnel")
        self.spsessions[0].execute("interface tunnel t0 create %s %s 32 auto gre"%(self.auto5spa_bvi0,self.auto5spb_bvi0))
        self.spsessions[1].execute("interface tunnel t0 create %s %s 32 auto gre"%(self.auto5spb_bvi0,self.auto5spa_bvi0))
        self.spsessions[0].execute("interface tunnel t0 admin up")
        self.spsessions[1].execute("interface tunnel t0 admin up")

        self.spsessions[0].execute("show interface tunnel t0 brief")
        self.spsessions[1].execute("show interface tunnel t0 brief")
        self.wtest_no_accel()
        self.spsessions[0].execute("no interface tunnel t0")
        self.spsessions[1].execute("no interface tunnel t0")

        self.step.genStep("Verify no acceleration with non-IPSEC tunnel,and only client side with IPSEC override")
        self.spsessions[0].execute("interface tunnel t0 create %s %s 32 auto gre" % (self.auto5spa_bvi0, self.auto5spb_bvi0))
        self.spsessions[1].execute("interface tunnel t0 create %s %s 32 auto gre" % (self.auto5spb_bvi0, self.auto5spa_bvi0))
        self.spsessions[0].execute("interface tunnel t0 admin up")
        self.spsessions[1].execute("interface tunnel t0 admin up")
        self.spsessions[0].execute("system ssl-ipsec-override enable")

        self.spsessions[0].execute("show interface tunnel t0 brief")
        self.spsessions[1].execute("show interface tunnel t0 brief")
        self.wtest_no_accel()
        self.spsessions[0].execute("no interface tunnel t0")
        self.spsessions[1].execute("no interface tunnel t0")
        self.spsessions[0].execute("system ssl-ipsec-override disable")

        self.step.genStep("Verify no acceleration with non-IPSEC tunnel,and only server side with IPSEC override")
        self.spsessions[0].execute("interface tunnel t0 create %s %s 32 auto gre" % (self.auto5spa_bvi0, self.auto5spb_bvi0))
        self.spsessions[1].execute("interface tunnel t0 create %s %s 32 auto gre" % (self.auto5spb_bvi0, self.auto5spa_bvi0))
        self.spsessions[0].execute("interface tunnel t0 admin up")
        self.spsessions[1].execute("interface tunnel t0 admin up")
        self.spsessions[1].execute("system ssl-ipsec-override enable")

        self.spsessions[0].execute("show interface tunnel t0 brief")
        self.spsessions[1].execute("show interface tunnel t0 brief")
        self.wtest_no_accel()
        self.spsessions[0].execute("no interface tunnel t0")
        self.spsessions[1].execute("no interface tunnel t0")
        self.spsessions[1].execute("system ssl-ipsec-override disable")

        self.step.genStep("Verify acceleration with non-IPSEC tunnel,but with IPSEC override setting on both sides")
        self.spsessions[0].execute("interface tunnel t0 create %s %s 32 auto gre" % (self.auto5spa_bvi0, self.auto5spb_bvi0))
        self.spsessions[1].execute("interface tunnel t0 create %s %s 32 auto gre" % (self.auto5spb_bvi0, self.auto5spa_bvi0))
        self.spsessions[0].execute("interface tunnel t0 admin up")
        self.spsessions[1].execute("interface tunnel t0 admin up")
        self.spsessions[0].execute("system ssl-ipsec-override enable")
        self.spsessions[1].execute("system ssl-ipsec-override enable")

        self.spsessions[0].execute("show interface tunnel t0 brief")
        self.spsessions[1].execute("show interface tunnel t0 brief")
        self.wtest_accel()
        self.spsessions[0].execute("no interface tunnel t0")
        self.spsessions[1].execute("no interface tunnel t0")
        self.spsessions[0].execute("system ssl-ipsec-override disable")
        self.spsessions[1].execute("system ssl-ipsec-override disable")

        self.step.genStep("Verify acceleration with IPSEC tunnel")
        self.spsessions[0].execute("interface tunnel t0 create %s %s 32 auto gre" % (self.auto5spa_bvi0, self.auto5spb_bvi0))
        self.spsessions[1].execute("interface tunnel t0 create %s %s 32 auto gre" % (self.auto5spb_bvi0, self.auto5spa_bvi0))
        self.spsessions[0].execute("interface tunnel t0 ipsec enable")
        self.spsessions[1].execute("interface tunnel t0 ipsec enable")
        self.spsessions[0].execute("interface tunnel t0 admin up")
        self.spsessions[1].execute("interface tunnel t0 admin up")

        self.spsessions[0].execute("show interface tunnel t0 brief")
        self.spsessions[1].execute("show interface tunnel t0 brief")
        self.wtest_accel()
        self.spsessions[0].execute("no interface tunnel t0")
        self.spsessions[1].execute("no interface tunnel t0")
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
