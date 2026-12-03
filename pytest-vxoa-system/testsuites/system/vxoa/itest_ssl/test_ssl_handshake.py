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
    pytest.mark.SslHandshake
]
class SslHandshake(FlowsHelpers,TestCase):
    """
    VXOA-43697:Generate certificate and private key file,copy certificate and key to each
    appliance,make sure the httpd server is stopped,run tests.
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
        self.auto5tgb_eht1=self.drive_data['auto5tgb_eth1'][0]
        self.auto5tga_address=self.drive_data['auto5tga_address']
        self.ntpserver=self.drive_data['ntpserver'][0]
        self.spsession_cli_shell_0 = ApplianceSession(self.sps[0])
        self.spsession_cli_shell_1 = ApplianceSession(self.sps[1])

    def dump_status(self):
        self.spsessions[0].execute("tunbug hx")
        self.spsessions[1].execute("tunbug hx")


    def wtest(self,testname):
        SSL_HANDSHAKE="/tools/bin/ssl_handshake"
        self.dump_status()
        self.step.genStep("Start server and give it a chance to get going")
        self.tgb.execute("%s -s %s"%(SSL_HANDSHAKE,testname))
        time.sleep(2)

        self.step.genStep("Start client")
        self.tga.execute("%s -c %s %s"%(SSL_HANDSHAKE,self.auto5tgb_eht1,testname))

        self.step.genStep("Start a flow")
        time.sleep(10)
        self.tga.execute("killall -9 ssl_handshake")
        self.tgb.execute("killall -9 ssl_handshake")
        self.dump_status()


    def restore_hosts(self):
        self.step.genStep("Restore original hosts file from the backup")
        hosts="/etc/hosts"
        hosts_bak="/tmp/ssl_test/hosts.original"
        self.tga.execute("/bin/ls %s"%(hosts_bak))
        self.tga.execute("/bin/cp -f %s %s"%(hosts_bak,hosts))

    def remove_dirs(self):
        self.step.genStep("Remove test directories and files")
        self.step.genStep("Remove existing directories")
        dir="/tmp/ssl_test"
        self.tga.execute("/bin/rm -rf %s"%(dir))
        self.tga.execute("/bin/ls -d %s"%(dir))


    def test_SslHandshake(self):
        deleteTunnel(self.spsessions)
        self.step.genStep("Generate certificate and private key file")
        self.step.genStep("We need any old certificate to enable SSL.Use the one from ssl_conn.")
        SSL_CONN="/tools/bin/ssl_conn"
        self.tga.execute("%s sslcert > /tmp/ssl_conn.crt"%(SSL_CONN))
        self.tga.execute("%s sslkey > /tmp/ssl_conn.key"%(SSL_CONN))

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
        self.spsessions[0].execute("interface tunnel t0 create %s %s 32 auto gre"%(self.auto5spa_bvi0,self.auto5spb_bvi0))
        self.spsessions[1].execute("interface tunnel t0 create %s %s 32 auto gre"%(self.auto5spb_bvi0,self.auto5spa_bvi0))
        self.spsessions[0].execute("interface tunnel t0 ipsec enable")
        self.spsessions[1].execute("interface tunnel t0 ipsec enable")
        self.spsessions[0].execute("interface tunnel t0 admin up")
        self.spsessions[1].execute("interface tunnel t0 admin up")

        self.spsessions[0].execute("show interface tunnel t0 brief")
        self.spsessions[1].execute("show interface tunnel t0 brief")

        self.step.genStep("Run tests")
        self.wtest('alert_v2')
        self.wtest('ms_turn')
        self.wtest('bad_rec')
        self.wtest('short_hdr')
        self.wtest('long_rec')

        self.step.genStep("Clean up")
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
