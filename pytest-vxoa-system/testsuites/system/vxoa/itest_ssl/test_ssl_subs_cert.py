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
    pytest.mark.SslSubsCert
]
class SslSubsCert(FlowsHelpers,TestCase):
    """
    VXOA-43708:Generate certificate key file,Copy certificate to each appliance,Log in
    appliances,Add domain,create tunnel,and wait for it to come up,Run traffic and make
    sure the flow is ssl-accelerated,Insert steps here to be executed on each loop,
    Run traffic and make sure the flow is no longer ssl-accelerated(only checking default
    version and rsa key size)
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


    def test_SslSubsCert(self):
        self.step.genStep("Generate certificate key file")
        deleteTunnel(self.spsessions)
        TCPPERF="/tools/bin/tcpperf"
        self.tga.execute("%s -sslcert > /tmp/tcpperf.crt")
        self.tga.execute("%s -sslcert@2048 > /tmp/tcpperf2048.crt")

        self.step.genStep("Copy certificate to each appliance")
        self.spsessions[0].execute("scp root@%s:/tmp/tcpperf.crt /tmp"%(self.auto5tga_address))
        self.spsessions[0].execute(lab_credentials.get('root_password'))
        self.spsessions[0].execute("scp root@%s:/tmp/tcpperf2048.crt /tmp"%(self.auto5tga_address))
        self.spsessions[0].execute(lab_credentials.get('root_password'))
        self.spsessions[1].execute("scp root@%s:/tmp/tcpperf.crt /tmp"%(self.auto5tga_address))
        self.spsessions[1].execute(lab_credentials.get('root_password'))
        self.spsessions[1].execute("scp root@%s:/tmp/tcpperf2048.crt /tmp"%(self.auto5tga_address))
        self.spsessions[1].execute(lab_credentials.get('root_password'))

        self.step.genStep("Add domain,create tunnel,and wait for it to come up")
        self.spsessions[0].execute("_spsexec mdreq action /cn/sslpd/actions/add_domains domains string server")
        self.spsessions[1].execute("_spsexec mdreq action /cn/sslpd/actions/add_domains domains string server")
        self.spsessions[0].execute("_spsexec mdreq action /cn/sslpd/actions/add_domains domains string serv2048")
        self.spsessions[1].execute("_spsexec mdreq action /cn/sslpd/actions/add_domains domains string serv2048")

        self.spsessions[0].execute("interface tunnel t0 create %s %s 32 auto gre"%(self.auto5spa_bvi0,self.auto5spb_bvi0))
        self.spsessions[1].execute("interface tunnel t0 create %s %s 32 auto gre"%(self.auto5spb_bvi0,self.auto5spa_bvi0))
        self.spsessions[0].execute("interface tunnel t0 ipsec enable")
        self.spsessions[1].execute("interface tunnel t0 ipsec enable")
        self.spsessions[0].execute("interface tunnel t0 admin up")
        self.spsessions[1].execute("interface tunnel t0 admin up")

        self.spsessions[0].execute("route-map map1 10 match protocol ip any any")
        self.spsessions[0].execute("route-map map1 10 set tunnel t0")
        self.spsessions[1].execute("route-map map1 10 match protocol ip any any")
        self.spsessions[1].execute("route-map map1 10 set tunnel t0")

        self.spsessions[0].execute("ssl cert-substitution enable")
        self.spsessions[0].execute("ssl builtin-signing enable")
        self.spsessions[0].execute("ssl auth-certificate install cert-file /tmp/tcpperf.crt")
        self.spsessions[0].execute("ssl auth-certificate install cert-file /tmp/tcpperf2048.crt")

        self.spsessions[1].execute("ssl cert-substitution enable")
        self.spsessions[1].execute("ssl builtin-signing enable")
        self.spsessions[1].execute("ssl auth-certificate install cert-file /tmp/tcpperf.crt")
        self.spsessions[1].execute("ssl auth-certificate install cert-file /tmp/tcpperf2048.crt")

        self.spsessions[0].execute("show interface tunnel t0 brief")
        self.spsessions[1].execute("show interface tunnel t0 brief")

        self.step.genStep("Run traffic and make sure the flow is ssl-accelerated")
        version=['3','t10']
        rsa_size=['1024','2048']
        for version_param in version:
            for rsa_size_param in rsa_size:
                self.tgb.execute("/root/tools/bin/tcpperf -s -ssl version=%s cert=@%s key=@%s"%(version_param,rsa_size_param,rsa_size_param))
                self.tgb.execute("ps -Hfe")
                self.tgb.execute("netstat -a -l -v")
                time.sleep(5)
                self.tga.execute("/tools/bin/tcpperf -c %s -d 600 -n 1 -e 100000000 -ssl version=%s" % (self.auto5tgb_eth1,version_param))
                time.sleep(5)
                spa_output1 = self.spsessions[0].execute("show active-flows")
                spb_output1 = self.spsessions[1].execute("show active-flows")
                self.tga.execute("killall -9 tcpperf")
                self.tgb.execute("killall -9 tcpperf")
                time.sleep(5)

        self.step.genStep("Run traffic and make sure the flow is no longer ssl-accelerated(only checking default version and rsa key size)")
        self.spsessions[0].execute("_spsexec mdreq action /cn/sslpd/actions/del_domains domains string server")
        self.spsessions[1].execute("_spsexec mdreq action /cn/sslpd/actions/del_domains domains string server")
        self.spsessions[0].execute("_spsexec mdreq action /cn/sslpd/actions/del_domains domains string serv2048")
        self.spsessions[1].execute("_spsexec mdreq action /cn/sslpd/actions/del_domains domains string serv2048")
        time.sleep(5)

        self.tgb.execute("/root/tools/bin/tcpperf -s -ssl")
        self.tgb.execute("ps -Hfe")
        self.tgb.execute("netstat -a -l -v")
        time.sleep(5)
        self.tga.execute("/tools/bin/tcpperf -c %s -d 600 -n 1 -e 100000000 -ssl"%(self.auto5tgb_eth1))
        time.sleep(5)
        spa_output2 = self.spsessions[0].execute("show active-flows")
        spb_output2 = self.spsessions[1].execute("show active-flows")
        self.tga.execute("killall -9 tcpperf")
        self.tgb.execute("killall -9 tcpperf")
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
