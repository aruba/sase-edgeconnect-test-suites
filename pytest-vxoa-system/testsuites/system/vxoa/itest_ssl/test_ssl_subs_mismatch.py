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
    pytest.mark.SslSubsMismatch
]
class SslSubsMismatch(FlowsHelpers,TestCase):
    """
    VXOA-43797:Generate certificate file,Copy certificate to each appliance,
    Make sure the httpd server is stopped,Log in appliances,Create a tunnel and wait
    for it to come up,Enable substitute certs with a non-matching domain so ssl proxy
    is active even without a certificate.Verify on both sides,client side,server side.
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
        self.auto5tgb_eth1 = self.tb_para['TG2_DPIP']
        self.auto5tga_address=self.drive_data['auto5tga_address'][0]
        self.spsession_cli_shell_0 = ApplianceSession(self.sps[0])
        self.spsession_cli_shell_1 = ApplianceSession(self.sps[1])



    def dump_stats(self):
        self.spsessions[0].execute("tunbug hx")
        self.spsessions[1].execute("tunbug hx")

    def dump_flows(self):
        self.spsessions[0].execute("tunbug 722")
        self.spsessions[0].execute("tunbug 723")
        self.spsessions[1].execute("tunbug 722")
        self.spsessions[1].execute("tunbug 723")


    def wtest(self,expect,version,cipher):
        SSL_CONN="/tools/bin/ssl_conn"
        self.dump_stats()
        self.step.genStep("Start server and give it a chance to get going")
        self.tgb.execute("%s -s version=%s cipher=%s ocsp=true > /dev/null &"%(SSL_CONN,version,cipher))
        time.sleep(2)
        self.step.genStep("Start client and give it a chance to get going")
        self.tga.execute("%s -c %s > /dev/null &"%(SSL_CONN,self.auto5tgb_eth1))
        time.sleep(2)
        self.step.genStep("Start a flow")
        output_flow=self.tga.execute("%s connect id=a version=%s cipher=%s ocsp=true"%(SSL_CONN,version,cipher))

        self.step.genStep("Send some data on the flow")
        self.tga.execute("%s status id=a"%(SSL_CONN))
        time.sleep(2)

        self.step.genStep("Send a heartbeat to test the extension")
        self.tga.execute("%s heartbeat id=a"%(SSL_CONN))
        time.sleep(2)

        if expect=='pass':
            self.step.genStep("Insert steps here for when expression is true")
            spa_output1=self.spsessions[0].execute("show active-flows")
            spb_output1=self.spsessions[1].execute("show active-flows")
        else:
            spa_output2=self.spsessions[0].execute("show active-flows")
            spb_output2=self.spsessions[1].execute("show active-flows")
        self.dump_flows()
        self.dump_stats()
        self.tga.execute("killall -9 ssl_conn")
        self.tgb.execute("killall -9 ssl_conn")

    def wtest_no_accel(self):
        self.wtest('fail','t10','AES256-SHA')
        self.wtest('fail','t12','DHE-RSA-AES256-SHA')
        self.wtest('fail','t12','ECDHE-RSA-AES256-SHA')

    def wtest_accel(self):
        self.wtest('pass','t10','AES256-SHA')
        self.wtest('pass','t12','DHE-RSA-AES256-SHA')
        self.wtest('pass','t12','ECDHE-RSA-AES256-SHA')



    def test_SslSubsMismatch(self):
        self.step.genStep("Generate certificate key file")
        deleteTunnel(self.spsessions)
        SSL_CONN="/tools/bin/ssl_conn"
        self.tga.execute("%s sslcert > /tmp/ssl_conn.crt"%(SSL_CONN))
        self.step.genStep("Copy certificate to each appliance")

        applianceCliToShell(self.spsession_cli_shell_0)
        applianceCliToShell(self.spsession_cli_shell_1)
        self.spsession_cli_shell_0.execute("scp root@%s:/tmp/ssl_conn.crt /tmp"%(self.auto5tga_address))
        self.spsession_cli_shell_0.execute(lab_credentials.get('root_password'))
        self.spsession_cli_shell_1.execute("scp root@%s:/tmp/ssl_conn.crt /tmp"%(self.auto5tga_address))
        self.spsession_cli_shell_1.execute(lab_credentials.get('root_password'))
        applianceShellToCli(self.spsession_cli_shell_0)
        applianceShellToCli(self.spsession_cli_shell_1)

        self.step.genStep("Make sure the httpd server is stopped")
        self.tga.execute("service httpd stop")
        self.tgb.execute("service httpd stop")

        self.step.genStep("Create a tunnel and wait for it to come up")
        self.spsessions[0].execute("interface tunnel t0 create %s %s 32 auto gre"%(self.auto5spa_bvi0,self.auto5spb_bvi0))
        self.spsessions[1].execute("interface tunnel t0 create %s %s 32 auto gre"%(self.auto5spb_bvi0,self.auto5spa_bvi0))
        self.spsessions[0].execute("interface tunnel t0 ipsec enable")
        self.spsessions[1].execute("interface tunnel t0 ipsec enable")

        self.spsessions[0].execute("ssl cert-substitution enable")
        self.spsessions[0].execute("ssl builtin-signing enable")
        self.spsessions[0].execute("ssl auth-certificate install cert-file /tmp/ssl_conn.crt")

        self.spsessions[1].execute("ssl cert-substitution enable")
        self.spsessions[1].execute("ssl builtin-signing enable")
        self.spsessions[1].execute("ssl auth-certificate install cert-file /tmp/ssl_conn.crt")

        self.spsessions[0].execute("interface tunnel t0 admin up")
        self.spsessions[1].execute("interface tunnel t0 admin up")
        self.spsessions[0].execute("show interface tunnel t0 brief")
        self.spsessions[1].execute("show interface tunnel t0 brief")

        self.step.genStep("Enable substitute certs with a non-matching domain so ssl proxy is active even without a certificate")
        self.spsessions[0].execute("_spsexec mdreq action /cn/sslpd/actions/add_domains domains string nomatch")
        self.spsessions[1].execute("_spsexec mdreq action /cn/sslpd/actions/add_domains domains string nomatch")

        self.step.genStep("Verify no acceleration with no matching substitution on both sides")
        self.spsessions[0].execute("_spsexec mdreq action /cn/sslpd/actions/del_domains domains string server")
        self.spsessions[1].execute("_spsexec mdreq action /cn/sslpd/actions/del_domains domains string server")
        self.wtest_no_accel()

        self.step.genStep("Verify no acceleration with no matching substitution on client sides")
        self.spsessions[0].execute("_spsexec mdreq action /cn/sslpd/actions/del_domains domains string server")
        self.spsessions[1].execute("_spsexec mdreq action /cn/sslpd/actions/add_domains domains string server")
        self.wtest_no_accel()

        self.step.genStep("Verify no acceleration with no matching substitution on server sides")
        self.spsessions[0].execute("_spsexec mdreq action /cn/sslpd/actions/add_domains domains string server")
        self.spsessions[1].execute("_spsexec mdreq action /cn/sslpd/actions/del_domains domains string server")
        self.wtest_no_accel()

        self.step.genStep("Verify successful acceleration with substitution on both sides")
        self.spsessions[0].execute("_spsexec mdreq action /cn/sslpd/actions/add_domains domains string server")
        self.spsessions[1].execute("_spsexec mdreq action /cn/sslpd/actions/add_domains domains string server")
        self.wtest_accel()

        self.step.genStep("Clean up")
        self.spsessions[0].execute("_spsexec mdreq action /cn/sslpd/actions/del_domains domains string nomatch")
        self.spsessions[1].execute("_spsexec mdreq action /cn/sslpd/actions/del_domains domains string nomatch")
        self.spsessions[0].execute("_spsexec mdreq action /cn/sslpd/actions/del_domains domains string server")
        self.spsessions[1].execute("_spsexec mdreq action /cn/sslpd/actions/del_domains domains string server")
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
