import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_http_offshore2,
    pytest.mark.test_ipsla_http_lan0_mix_master_backup_down_decreasevrrp_up_increasevrrp
]
class TestIpslaHTTPLan0MixMasterBackupDownDecreaseVRRPUpIncreaseVRRP(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-41924: Configure multiple VRRP groups on Lan0 (mix of master/backup); Set monitor type=HTTP Ping, URL=www.XYZ.com, Interface=Lan0, down=decrease vrrp priority, up=increase vrrp priority; during IP SLA down verify all vrrp priority decrease/increase for all group
    author: ytan
    """

    def init(self):
        """

        """
        self.attributes_type = self.drive_data['attributes_type'][0]
        self.action_port = self.drive_data['action_port'][0]
        self.dn_action = self.drive_data['down_action_http'][1]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][0]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][0]
        self.up_action = self.drive_data['up_action_http'][1]
        self.monitor_port = self.drive_data['monitor_port'][0]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.delta = 10
        self.default_prio = 128
        self.sess = self.spsessions[2]

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tgs_info = createSpecificTgInfos(['offshore2-tga', 'offshore2-tgb'], params_match_rule = 'full')
        self.tga = self.tgs_info[0]  # Traffic Generator A
        self.tgb = self.tgs_info[1]  # Traffic Generator B
        self.sps = [
            ApMgmGlobals.getApplianceByIndex('a'),
            ApMgmGlobals.getApplianceByIndex('b'),
            ApMgmGlobals.getApplianceByIndex('c')
        ]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wanemsessions = [createWanemCliSession(), createWanemCliSession(1)]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tunnel_names = []

        self.url = lab_credentials.get('ipsla_host')
        #self.testbed_eth0_gateway = "<redacted-ip>"
        self.testbed_eth0_gateway = (lab_credentials.get('ip_2132'))

        self.proxy_address = ""
        self.user_agent = ""
        self.proxy_port = 0
        self.http_request_timeout = 5
        self.interface = None
        self.keep_alive_interval = 30
        self.mark_up_after_x_succeed = 2
        self.mark_down_after_x_Failed = 1
        self.monitor_sampling_interval = 30

        self.down_action = None
        self.up_action = None
        self.comment = ""
        self.metric_default = 50

        self.tCli = TunnelsCli()
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()

        self.beyond818 = compareApplianceVersion(self.spsessions[0], "8.1.8")
        self.beyond901 = compareApplianceVersion(self.spsessions[0], "9.0.1")
        self.beyond833 = compareApplianceVersion(self.spsessions[0], "8.3.3")

        if self.beyond818:
            self.step.genStep('Starting to test the function of IP SLA.')
        else:
            self.step.genStep('Stoping testing the function of IP SLA because no IP SLA on this version.')
            sys.exit(0)

        self.sess = self.spsessions[2]
        self.route_sess = self.tga['tgsess'] # This configured for tga/wanem1 session which needs to configure post routing and forward
        self.init()

    def before(self):
        self.configNexthopForLan(self.sps[2], eth1_ip=(lab_credentials.get('ip_0862')), interface_name='lan0')
        self.step.genStep('Configure VRRP on appliance on spc.')
        vrrp_cmds_spc = [("interface lan0 vrrp 50 ip " + lab_credentials.get('ip_0859')),
                       ("interface lan0 vrrp 51 ip " + lab_credentials.get('ip_0863')),
                       "interface lan0 vrrp 50 admin up",
                       "interface lan0 vrrp 50 priority 118",
                       "interface lan0 vrrp 51 admin up",
                       "interface lan0 vrrp 51 priority 138"]
        for cmd in vrrp_cmds_spc:
            self.sess.execute(cmd)
        vrrp_cmds_spa = [("interface lan0 vrrp 50 ip " + lab_credentials.get('ip_0859')),
                         ("interface lan0 vrrp 51 ip " + lab_credentials.get('ip_0863')),
                         "interface lan0 vrrp 50 admin up",
                         "interface lan0 vrrp 50 priority 128",
                         "interface lan0 vrrp 51 admin up",
                         "interface lan0 vrrp 51 priority 128"]
        for cmd in vrrp_cmds_spa:
            self.spsessions[0].execute(cmd)

        self.tga['tgsess'].execute(("ip route del default via " + lab_credentials.get('ip_0859') + " dev eth1"))
       # self.tga['tgsess'].execute("ip route add default via <redacted-ip> dev eth0")
        self.tga['tgsess'].execute(("ip route add default via " + lab_credentials.get('ip_2132') + " dev eth0"))

    def configHTTPIPSLA(self):
        self.step.genStep('Add IP SLA rule for HTTP Ping monitor on appliance.')
        json_data = {
            self.mgr_http_monitor: {
                "mgrName": self.mgr_http_monitor,
                "operation": {
                    self.opr_http_monitor: {
                        "type": "http-monitor",
                        "http-monitor-url": self.url,
                        "http-timeout": str(self.http_request_timeout),
                        "ka": str(self.keep_alive_interval),
                        "up-thresh": self.mark_up_after_x_succeed,
                        "dn-thresh": self.mark_down_after_x_Failed,
                        "port-name": self.monitor_port
                    }
                },
                "upAction": {
                    self.up_action: {
                        "type": self.drive_data['attributes_type'][3],
                        "port-name": self.action_port,
                        "inc": str(self.delta)
                    }
                },
                "downAction": {
                    self.dn_action: {
                        "type": self.drive_data['attributes_type'][3],
                        "port-name": self.action_port,
                        "dec": str(self.delta)
                    }
                },
                "enable": True,
                "comment": "",
                "interval": str(self.monitor_sampling_interval),
                "gms_marked": False
            }
        }
        ret = appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, json_data, self.sps[2])
        self.step.genStep("Create IPSLA Response: %s" % ret)

    def getVRRPstatus(self, interface):
        self.step.genStep('Get the current status of VRRP:')
        response = self.sess.execute('show vrrp brief')
        lines = response.split("\r\n")
        lines_count = len(lines)
        pri_list = []
        for j in range(lines_count):
            row = lines[j].strip().split()
            if len(row) > 0 and row[0] != "show" and row[0] != "Intf" and row[0] != "%" and row[0] == interface:
                if row[0]:
                    self.step.genStep(
                        'In group %s, Interface %s - Priority is %s, State is %s' % (row[1], row[0], row[7], row[5]))
                    if row[0] == interface:
                        pri_list.append(row[8])
        return pri_list

    def checkDownResults(self):
        for i in range(30):
            pri_list = self.getVRRPstatus(self.action_port)
            self.step.genInfo("pri_list %s" % pri_list)
            if self.up_status == 1:
                if "118" in pri_list and "138" in pri_list:
                    self.step.genInfo('After ipsla down, the prio change back to %s'% str(pri_list))
                    self.step.genStep('Decrease vrrp prio works well.')
                    return
            elif self.up_status == 0:
                if "108" in pri_list and "128" in pri_list:
                    self.step.genInfo('After ipsla down, the prio change back to %s' % str(pri_list))
                    self.step.genStep('Decrease vrrp prio works well.')
                    return
            else:
                time.sleep(2)
        assert_true(False, "Decrease vrrp prio works failed.")

    def checkUpResults(self):
        for i in range(30):
            pri_list = self.getVRRPstatus(self.action_port)
            if ("128" in pri_list and "148" in pri_list) or ("118" in pri_list and "138" in pri_list):
                if "128" in pri_list and "148" in pri_list:
                    self.up_status = 1
                else:
                    self.up_status = 0
                self.step.genInfo('After ipsla up , the prio changed to %s' % str(pri_list))
                self.step.genStep('VRRP prio restore.')
                return
            else:
                time.sleep(2)
        assert_true(False, "VRRP prio restore failed.")

    def tearDown_Case(self):
        self.step.genInfo("Remove vrrp on appliance")
        self.spsessions[0].execute("no interface lan0 vrrp 50")
        self.spsessions[0].execute("no interface lan0 vrrp 51")
        self.spsessions[2].execute("no interface lan0 vrrp 50")
        self.spsessions[2].execute("no interface lan0 vrrp 51")
        #self.tga['tgsess'].execute("ip route del default via <redacted-ip> dev eth0")
        self.tga['tgsess'].execute(("ip route del default via " + lab_credentials.get('ip_2132') + " dev eth0"))
        self.tga['tgsess'].execute(("ip route add default via " + lab_credentials.get('ip_0859') + " dev eth1"))

    def test_ipsla_http_lan0_mix_master_backup_down_decreasevrrp_up_increasevrrp(self):
        self.systemVxoaIPSLATemp()
