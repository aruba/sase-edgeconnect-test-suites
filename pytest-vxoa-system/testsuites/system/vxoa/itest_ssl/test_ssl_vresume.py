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
    pytest.mark.SslVResume
]
class SslResume(FlowsHelpers,TestCase):
    """
    VXOA-43702:Run tests with traditional session ids, Run tests with session tickets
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
        self.wanem=createWanemCliSession()
        self.wanem1_ip=self.drive_data['auto5wanem1_eth1'][0]
        self.spa_ip=self.drive_data['auto5spa'][0]
        self.spb_ip=self.drive_data['auto5spb'][0]
        self.auto5tga_address = self.drive_data['auto5tga_address'][0]
        self.auto5tgb_eth1 = self.tb_para['TG2_DPIP']
        self.spsession_cli_shell_0 = ApplianceSession(self.sps[0])
        self.spsession_cli_shell_1 = ApplianceSession(self.sps[1])

    def setup(self,ticket):
        self.spsessions[0].execute("show interface tunnel t0 brief")
        self.spsessions[1].execute("show interface tunnel t0 brief")
        self.step.genStep("Start server and give it a chance to get going")
        if ticket=='true':
            self.tgb.execute("/tools/bin/ssl_conn -s ticket=true > /dev/null &")
        else:
            self.tgb.execute("/tools/bin/ssl_conn -s > /dev/null &")
        time.sleep(5)
        self.step.genStep("Start client and give it a chance to get going")
        self.tga.execute("/tools/bin/ssl_conn -c %s > /dev/null &" % (self.auto5tgb_eth1))
        time.sleep(5)


    def create_flow_ticket(self,id,version,cipher,ticket):
        self.spsessions[0].execute("tunbug hx")
        self.spsessions[1].execute("tunbug hx")
        if ticket=='true':
            self.tga.execute("/tools/bin/ssl_conn connect id=%s ticket=true version=%s cipher=%s &" % (id, version, cipher))
        else:
            self.tga.execute("/tools/bin/ssl_conn connect id=%s version=%s cipher=%s &" % (id, version, cipher))
        self.step.genStep("Send some data on flow")
        self.tga.execute("/tools/bin/ssl_conn status id=%s &"%(id))
        time.sleep(5)
        spa_output1 = self.spsessions[0].execute("show active-flows")
        spb_output1 = self.spsessions[1].execute("show active-flows")
        self.tga.execute("killall -9 ssl_conn")
        self.spsessions[0].execute("tunbug 722")
        self.spsessions[0].execute("tunbug 723")
        self.spsessions[1].execute("tunbug 722")
        self.spsessions[1].execute("tunbug 723")
        self.spsessions[0].execute("tunbug hx")
        self.spsessions[1].execute("tunbug hx")
        self.tga.execute("/tools/bin/ssl_conn status id=%s &"%(id))
        time.sleep(10)
        spa_output2 = self.spsessions[0].execute("show active-flows")
        spb_output2 = self.spsessions[1].execute("show active-flows")

    def resume_flow_ticket(self,id,session,version,cipher,ticket):
        self.spsessions[0].execute("tunbug hx")
        self.spsessions[1].execute("tunbug hx")
        if ticket=='true':
            self.tga.execute("/tools/bin/ssl_conn connect id=%s resume=%s ticket=true version=%s cipher=%s" % (id,session,version, cipher))
        else:
            self.tga.execute("/tools/bin/ssl_conn connect id=%s resume=%s version=%s cipher=%s" % (id,session,version, cipher))
        time.sleep(5)
        spa_output3 = self.spsessions[0].execute("show active-flows")
        spb_output3 = self.spsessions[1].execute("show active-flows")
        self.tga.execute("/tools/bin/ssl_conn close id=%s"%(id))
        self.spsessions[0].execute("tunbug 722")
        self.spsessions[0].execute("tunbug 723")
        self.spsessions[1].execute("tunbug 722")
        self.spsessions[1].execute("tunbug 723")
        self.spsessions[0].execute("tunbug hx")
        self.spsessions[1].execute("tunbug hx")

    def resume_no_flow(self,id,session,version,cipher,ticket):
        if ticket=='true':
            self.tga.execute("/tools/bin/ssl_conn connect ticket=true id=%s resume=%s ticket=true version=%s cipher=%s"%(id,session,version,cipher))
        else:
            self.tga.execute("/tools/bin/ssl_conn connect id=%s resume=%s version=%s cipher=%s"%(id,session,version,cipher))
        spa_output4=self.spsessions[0].execute("show active-flows")
        spb_output4=self.spsessions[1].execute("show active-flows")

    def teardown_ssl(self):
        self.tga.execute("killall -9 ssl_conn")
        self.tgb.execute("killall -9 ssl_conn")

    def wtest_reboot_sp1_ticket(self,ticket):
        self.step.genStep("If we were involved in a flow originally,then session resumption won't work if we aren't in the flow")
        self.step.genStep("again because we used different keys with the server and client and they don't know that.")
        self.setup(ticket)
        self.create_flow_ticket('a','t10','AES256-SHA',ticket)
        self.spsessions[0].execute("reboot")
        time.sleep(180)
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.spsessions[0].execute("show interface tunnel t0 brief")
        self.spsessions[1].execute("show interface tunnel t0 brief")
        self.resume_no_flow('resa','a','t10','AES256-SHA',ticket)
        self.teardown_ssl()

    def wtest_reboot_sp2_ticket(self, ticket):
        self.step.genStep("If we were involved in a flow originally,then session resumption won't work if we aren't in the flow")
        self.step.genStep("again because we used different keys with the server and client and they don't know that.")
        self.setup(ticket)
        self.create_flow_ticket('a', 't10', 'AES256-SHA', ticket)
        self.spsessions[1].execute("reboot")
        time.sleep(180)
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.spsessions[0].execute("show interface tunnel t0 brief")
        self.spsessions[1].execute("show interface tunnel t0 brief")
        self.resume_no_flow('resa', 'a', 't10', 'AES256-SHA', ticket)
        self.teardown_ssl()

    def wtest_reboot_both(self, ticket):
        self.step.genStep("If we were involved in a flow originally,then session resumption won't work if we aren't in the flow")
        self.step.genStep("again because we used different keys with the server and client and they don't know that.")
        self.setup(ticket)
        self.create_flow_ticket('a', 't10', 'AES256-SHA', ticket)
        self.spsessions[0].execute("reboot")
        self.spsessions[1].execute("reboot")
        time.sleep(180)
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.spsessions[0].execute("show interface tunnel t0 brief")
        self.spsessions[1].execute("show interface tunnel t0 brief")
        self.resume_no_flow('resa', 'a', 't10', 'AES256-SHA', ticket)
        self.teardown_ssl()

    def wtest_restart_server(self,ticket):
        self.setup(ticket)
        self.step.genStep("create_flow -ticket $ticket -id a -version t10 -cipher AES256-SHA")
        self.create_flow_ticket('a', 't10', 'AES256-SHA', ticket)
        self.step.genStep("create_flow -ticket $ticket -id d -version t12 -cipher DHE-RSA-AES256-SHA")
        self.create_flow_ticket('d', 't12', 'DHE-RSA-AES256-SHA', ticket)
        self.step.genStep("create_flow -ticket $ticket -id e -version t12 -cipher ECDHE-RSA-AES256-SHA")
        self.create_flow_ticket('e', 't12', 'ECDHE-RSA-AES256-SHA', ticket)
        self.tgb.execute("killall -9 ssl_conn")
        self.step.genStep("Restart server and give it a chance to get going")
        if ticket=='true':
            self.tgb.execute("/tools/bin/ssl_conn -s ticket=true")
        else:
            self.tgb.execute("/tools/bin/ssl_conn -s")
        time.sleep(5)
        self.step.genStep("resume_flow -ticket $ticket -id resa -session a -version t10 -cipher AES256-SHA")
        self.resume_flow_ticket('rese', 'a', 't10', 'AES256-SHA', ticket)
        self.step.genStep("resume_flow -ticket $ticket -id resd -session d -version t12 -cipher DHE-RSA-AES256-SHA")
        self.resume_flow_ticket('resd', 'd', 't12', 'DHE-RSA-AES256-SHA', ticket)
        self.step.genStep("resume_flow -ticket $ticket -id rese -session e -version t12 -cipher ECDHE-RSA-AES256-SHA")
        self.resume_flow_ticket('rese', 'e', 't12', 'ECDHE-RSA-AES256-SHA', ticket)
        self.teardown_ssl()


    def wtest_reboot_both_restart_server(self,ticket):
        self.setup(ticket)
        self.step.genStep("create_flow -ticket $ticket -id a -version t10 -cipher AES256-SHA")
        self.create_flow_ticket('a', 't10', 'AES256-SHA', ticket)
        self.step.genStep("create_flow -ticket $ticket -id d -version t12 -cipher DHE-RSA-AES256-SHA")
        self.create_flow_ticket('d', 't12', 'DHE-RSA-AES256-SHA', ticket)
        self.step.genStep("create_flow -ticket $ticket -id e -version t12 -cipher ECDHE-RSA-AES256-SHA")
        self.create_flow_ticket('e', 't12', 'ECDHE-RSA-AES256-SHA', ticket)
        self.spsessions[0].execute("reboot")
        self.spsessions[1].execute("reboot")
        time.sleep(180)
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.spsessions[0].execute("show interface tunnel t0 brief")
        self.spsessions[1].execute("show interface tunnel t0 brief")
        self.tgb.execute("killall -9 ssl_conn")
        self.step.genStep("Restart server and give it a chance to get going")
        if ticket == 'true':
            self.tgb.execute("/tools/bin/ssl_conn -s ticket=true > /dev/null &")
        else:
            self.tgb.execute("/tools/bin/ssl_conn -s > /dev/null &")
        time.sleep(5)
        self.step.genStep("resume_flow -ticket $ticket -id resa -session a -version t10 -cipher AES256-SHA")
        self.resume_flow_ticket('rese', 'a', 't10', 'AES256-SHA', ticket)
        self.step.genStep("resume_flow -ticket $ticket -id resd -session d -version t12 -cipher DHE-RSA-AES256-SHA")
        self.resume_flow_ticket('resd', 'd', 't12', 'DHE-RSA-AES256-SHA', ticket)
        self.step.genStep("resume_flow -ticket $ticket -id rese -session e -version t12 -cipher ECDHE-RSA-AES256-SHA")
        self.resume_flow_ticket('rese', 'e', 't12', 'ECDHE-RSA-AES256-SHA', ticket)
        self.teardown_ssl()


    def test_SslVResume(self):
        self.step.genStep("prepare_testbed")
        deleteTunnel(self.spsessions)
        self.tga.execute("service httpd stop")
        self.tgb.execute("service httpd stop")
        self.step.genStep("Generate certificate and private key file")
        self.tga.execute("/tools/bin/ssl_conn sslcert > /tmp/ssl_conn.crt")
        self.tga.execute("/tools/bin/ssl_conn sslkey > /tmp/ssl_conn.key")

        self.step.genStep("Copy certificate and key to each appliance")
        applianceCliToShell(self.spsession_cli_shell_0)
        self.spsession_cli_shell_0.execute("scp root@%s:/tmp/ssl_conn.crt /tmp"%(self.auto5tga_address))
        self.spsession_cli_shell_0.execute(lab_credentials.get('root_password'))
        self.spsession_cli_shell_0.execute("scp root@%s:/tmp/ssl_conn.key /tmp"%(self.auto5tga_address))
        self.spsession_cli_shell_0.execute(lab_credentials.get('root_password'))
        applianceShellToCli(self.spsession_cli_shell_0)
        applianceCliToShell(self.spsession_cli_shell_1)
        self.spsession_cli_shell_1.execute("scp root@%s:/tmp/ssl_conn.crt /tmp"%(self.auto5tga_address))
        self.spsession_cli_shell_1.execute(lab_credentials.get('root_password'))
        self.spsession_cli_shell_1.execute("scp root@%s:/tmp/ssl_conn.key /tmp"%(self.auto5tga_address))
        self.spsession_cli_shell_1.execute(lab_credentials.get('root_password'))
        applianceShellToCli(self.spsession_cli_shell_1)

        self.step.genStep("Install certificate and key,create tunnel,and wait for it to come up")
        self.spsessions[0].execute("ssl host-certificate install cert-file /tmp/ssl_conn.crt key-file /tmp/ssl_conn.key")
        self.spsessions[1].execute("ssl host-certificate install cert-file /tmp/ssl_conn.crt key-file /tmp/ssl_conn.key")
        self.spsessions[0].execute("interface tunnel t0 create %s %s 32 auto gre"%(self.auto5spa_bvi0,self.auto5spb_bvi0))
        self.spsessions[1].execute("interface tunnel t0 create %s %s 32 auto gre"%(self.auto5spb_bvi0,self.auto5spa_bvi0))
        self.spsessions[0].execute("interface tunnel t0 ipsec enable")
        self.spsessions[1].execute("interface tunnel t0 ipsec enable")
        self.spsessions[0].execute("interface tunnel t0 admin up")
        self.spsessions[1].execute("interface tunnel t0 admin up")
        self.spsessions[0].execute("write memory")
        self.spsessions[1].execute("write memory")

        self.step.genStep("setup")
        self.step.genStep("Run tests with traditional session ids")
        ticket='false'
        self.setup(ticket)
        self.step.genStep("create_flow -ticket $ticket -id a -version t10 -cipher AES256-SHA")
        self.create_flow_ticket('a','t10','AES256-SHA',ticket)
        self.step.genStep("create_flow -ticket $ticket -id d -version t12 -cipher DHE-RSA-AES256-SHA")
        self.create_flow_ticket('d', 't12', 'DHE-RSA-AES256-SHA',ticket)
        self.step.genStep("create_flow -ticket $ticket -id e -version t12 -cipher ECDHE-RSA-AES256-SHA")
        self.create_flow_ticket('e', 't12', 'ECDHE-RSA-AES256-SHA',ticket)

        self.step.genStep("resume_flow -ticket $ticket -id resa -session a -version t10 -cipher AES256-SHA")
        self.resume_flow_ticket('rese','a','t10','AES256-SHA',ticket)
        self.step.genStep("resume_flow -ticket $ticket -id resd -session d -version t12 -cipher DHE-RSA-AES256-SHA")
        self.resume_flow_ticket('resd','d','t12','DHE-RSA-AES256-SHA',ticket)
        self.step.genStep("resume_flow -ticket $ticket -id rese -session e -version t12 -cipher ECDHE-RSA-AES256-SHA")
        self.resume_flow_ticket('rese','e','t12','ECDHE-RSA-AES256-SHA',ticket)
        self.teardown_ssl()
        self.wtest_reboot_sp1_ticket(ticket)
        self.wtest_reboot_sp2_ticket(ticket)
        self.wtest_reboot_both(ticket)
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wtest_restart_server(ticket)
        self.wtest_reboot_both_restart_server(ticket)

        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.setup(ticket)
        self.step.genStep("create_flow -ticket $ticket -id a -version t10 -cipher AES256-SHA")
        self.create_flow_ticket('a', 't10', 'AES256-SHA', ticket)
        self.step.genStep("create_flow -ticket $ticket -id d -version t12 -cipher DHE-RSA-AES256-SHA")
        self.create_flow_ticket('d', 't12', 'DHE-RSA-AES256-SHA', ticket)
        self.step.genStep("create_flow -ticket $ticket -id e -version t12 -cipher ECDHE-RSA-AES256-SHA")
        self.create_flow_ticket('e', 't12', 'ECDHE-RSA-AES256-SHA', ticket)

        self.step.genStep("resume_flow -ticket $ticket -id resa -session a -version t10 -cipher AES256-SHA")
        self.resume_flow_ticket('rese', 'a', 't10', 'AES256-SHA', ticket)
        self.step.genStep("resume_flow -ticket $ticket -id resd -session d -version t12 -cipher DHE-RSA-AES256-SHA")
        self.resume_flow_ticket('resd', 'd', 't12', 'DHE-RSA-AES256-SHA', ticket)
        self.step.genStep("resume_flow -ticket $ticket -id rese -session e -version t12 -cipher ECDHE-RSA-AES256-SHA")
        self.resume_flow_ticket('rese', 'e', 't12', 'ECDHE-RSA-AES256-SHA', ticket)
        self.teardown_ssl()

        self.step.genStep("setup")
        self.step.genStep("Run tests with session tickets")
        ticket = 'true'
        self.setup(ticket)
        self.step.genStep("create_flow -ticket $ticket -id a -version t10 -cipher AES256-SHA")
        self.create_flow_ticket('a', 't10', 'AES256-SHA', ticket)
        self.step.genStep("create_flow -ticket $ticket -id d -version t12 -cipher DHE-RSA-AES256-SHA")
        self.create_flow_ticket('d', 't12', 'DHE-RSA-AES256-SHA', ticket)
        self.step.genStep("create_flow -ticket $ticket -id e -version t12 -cipher ECDHE-RSA-AES256-SHA")
        self.create_flow_ticket('e', 't12', 'ECDHE-RSA-AES256-SHA', ticket)

        self.step.genStep("resume_flow -ticket $ticket -id resa -session a -version t10 -cipher AES256-SHA")
        self.resume_flow_ticket('rese', 'a', 't10', 'AES256-SHA', ticket)
        self.step.genStep("resume_flow -ticket $ticket -id resd -session d -version t12 -cipher DHE-RSA-AES256-SHA")
        self.resume_flow_ticket('resd', 'd', 't12', 'DHE-RSA-AES256-SHA', ticket)
        self.step.genStep("resume_flow -ticket $ticket -id rese -session e -version t12 -cipher ECDHE-RSA-AES256-SHA")
        self.resume_flow_ticket('rese', 'e', 't12', 'ECDHE-RSA-AES256-SHA', ticket)
        self.teardown_ssl()
        self.wtest_reboot_sp1_ticket(ticket)
        self.wtest_reboot_sp2_ticket(ticket)
        self.wtest_reboot_both(ticket)
        self.wtest_restart_server(ticket)
        self.wtest_reboot_both_restart_server(ticket)

        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.setup(ticket)
        self.step.genStep("create_flow -ticket $ticket -id a -version t10 -cipher AES256-SHA")
        self.create_flow_ticket('a', 't10', 'AES256-SHA', ticket)
        self.step.genStep("create_flow -ticket $ticket -id d -version t12 -cipher DHE-RSA-AES256-SHA")
        self.create_flow_ticket('d', 't12', 'DHE-RSA-AES256-SHA', ticket)
        self.step.genStep("create_flow -ticket $ticket -id e -version t12 -cipher ECDHE-RSA-AES256-SHA")
        self.create_flow_ticket('e', 't12', 'ECDHE-RSA-AES256-SHA', ticket)

        self.step.genStep("resume_flow -ticket $ticket -id resa -session a -version t10 -cipher AES256-SHA")
        self.resume_flow_ticket('rese', 'a', 't10', 'AES256-SHA', ticket)
        self.step.genStep("resume_flow -ticket $ticket -id resd -session d -version t12 -cipher DHE-RSA-AES256-SHA")
        self.resume_flow_ticket('resd', 'd', 't12', 'DHE-RSA-AES256-SHA', ticket)
        self.step.genStep("resume_flow -ticket $ticket -id rese -session e -version t12 -cipher ECDHE-RSA-AES256-SHA")
        self.resume_flow_ticket('rese', 'e', 't12', 'ECDHE-RSA-AES256-SHA', ticket)
        self.teardown_ssl()
        time.sleep(1)



    def tearDown(self):
        try:
            self.step.genStep("Restore changes.")
            resetTunnel(self.spsessions,self.sps)
            closeWanemCliSession(self.wanem)
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
