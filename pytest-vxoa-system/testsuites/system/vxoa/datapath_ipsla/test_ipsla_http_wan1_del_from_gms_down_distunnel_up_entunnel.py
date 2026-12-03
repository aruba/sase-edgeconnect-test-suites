import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_http_offshore7,
    pytest.mark.test_ipsla_http_wan1_del_from_gms_down_distunnel_up_entunnel
]
class TestIpslaHTTPWan1DelFromGMSDownDisTunnelUpENTunnel(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-42044: Delete an HTTP Ping IPSLA rule from Orchestrator
    author: ytan
    """

    def init(self):
        """
        ip-tracking action DN_ACTION_subnet-adv_4 attributes type=tun-up;tun-alias=pt_test
        ip-tracking action UP_ACTION_tun-dn_10 attributes type=tun-dn;tun-alias=pt_test
        ip-tracking manager MGR_http-monitor_2 attributes operation=OPR_http-monitor_3;up-action=UP_ACTION_tun-dn_10;dn-action=DN_ACTION_subnet-adv_4;interval=60
        ip-tracking operation OPR_http-monitor_3 attributes type=http-monitor;http-monitor-url=www.google.com;http-timeout=60;ka=90;up-thresh=2;dn-thresh=3;port-name=lan0
        """
        self.attributes_type = self.drive_data['attributes_type'][4]
        self.action_port = "wan1"
        self.dn_action = self.drive_data['down_action_http'][0]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][0]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][0]
        self.up_action = self.drive_data['up_action_http'][0]
        self.monitor_port = "wan1"
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.pt_name = "test_pt"
        self.acl_name = "test_acl"
        self.sess = self.spsessions[0]
        self.route_sess = self.wanemsessions[1]

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.tgs_info = createSpecificTgInfos(['offshore7-tga', 'offshore7-tgb'], params_match_rule='full')
        self.tga = self.tgs_info[0]  # Traffic Generator A
        self.tgb = self.tgs_info[1]  # Traffic Generator B
        self.sps = [
            ApMgmGlobals.getApplianceByIndex('a'),
            ApMgmGlobals.getApplianceByIndex('b')
        ]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wanemsessions = [createWanemCliSession(), createWanemCliSession(1)]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tunnel_names = []

        self.url = lab_credentials.get('ipsla_host')
        self.testbed_eth0_gateway = (lab_credentials.get('ip_0509'))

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
        self.fCli = FlowsCli()

        self.beyond818 = compareApplianceVersion(self.spsessions[0], "8.1.8")
        self.beyond901 = compareApplianceVersion(self.spsessions[0], "9.0.1")
        self.beyond833 = compareApplianceVersion(self.spsessions[0], "8.3.3")

        if self.beyond818:
            self.step.genStep('Starting to test the function of IP SLA.')
        else:
            self.step.genStep('Stoping testing the function of IP SLA because no IP SLA on this version.')
            sys.exit(0)

        self.sess = self.spsessions[0]
        self.route_sess = self.tga['tgsess']  # This configured for tga/wanem1 session which needs to configure post routing and forward
        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.nepks = ''
        for appliance in self.appliances:
            if 'OFFSHORE7-VXA' in appliance['hostName']:
                self.nepks = appliance['id']
        self.init()

    def before(self):
        self.createPassthroughTunnel(self.spsessions[0], from_ip=self.tb_para['SP3_APPIP'], to_ip=("0.0.0.0"))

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
                        "type": self.drive_data['attributes_type'][5],
                        "tun-alias": self.pt_name
                    }
                },
                "downAction": {
                    self.dn_action: {
                        "type": self.drive_data['attributes_type'][4],
                        "tun-alias": self.pt_name,
                        "port-name": self.action_port
                    }
                },
                "enable": True,
                "enabeStr": "Yes",
                "comment": "",
                "interval": str(self.monitor_sampling_interval),
                "gms_marked": False
            }
        }
        ret = appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, json_data, self.sps[0])
        self.step.genStep("Create IPSLA Response: %s" % ret)

    def after(self):
        json_data = {}
        ret = postGmsRestSession(GmsRestURL.GMS_IPSLA_MANAGER % self.nepks, json_data)
        self.step.genStep("Remove all IPSLA by GMS Response: %s" % ret)
        time.sleep(10)
        response = self.sess.execute("show ip-tracking summary")
        lines = response.splitlines()
        key_values = {}
        for line in lines:
            fields = line.split(":")
            if len(fields) == 2:
                key_values[fields[0].strip()] = fields[1].strip()
        assert_true(key_values['Manager Count'] == '0', "There is ipsla rule not deleted yet")

    def checkDownResults(self):
        pass

    def checkUpResults(self):
        pass

    def test_ipsla_http_wan1_del_from_gms_down_distunnel_up_entunnel(self):
        self.systemVxoaIPSLATemp()