import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.FIPS_Regression_FIPS2,
    pytest.mark.FIPS_Regression_VRF_FIPS2,
    pytest.mark.test_ipsla_http_label_change_wan0_down_distunnel_up_entunnel_FIPS2
]
class TestIpslaHTTPLabelChangeWan0DownDistunnelUpENTunnelFIPS2(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-42038: Verify HTTP ping with changing labels.
    author: ytan
    """

    def init(self):
        """
       ip-tracking action DN_ACTION_subnet-rmv_4 attributes type=subnet-rmv;port-name=wan0
       ip-tracking action UP_ACTION_tun-up_5 attributes type=tun-up;tun-alias=test_pt
       ip-tracking manager MGR_http-monitor_2 attributes operation=OPR_http-monitor_3;up-action=UP_ACTION_tun-up_5;dn-action=DN_ACTION_subnet-rmv_4;interval=30
       ip-tracking operation OPR_http-monitor_3 attributes type=http-monitor;http-monitor-url=www.google.com;http-timeout=30;ka=30;up-thresh=2;dn-thresh=3;port-name=wan0
        """
        self.attributes_type = self.drive_data['attributes_type'][4]
        self.action_port = self.drive_data['action_port'][1]
        self.dn_action = self.drive_data['down_action_http'][0]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][0]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][0]
        self.up_action = self.drive_data['up_action_http'][0]
        self.monitor_port = self.drive_data['monitor_port'][1]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.pt_name = "test_pt"
        self.sess = self.spsessions[0]
        self.vlan_interface_ip = (lab_credentials.get('ip_0897'))
        self.route_sess = self.wanemsessions[0]

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tgs_info = createSpecificTgInfos(['tga', 'tgb'], params_match_rule = 'full')
        self.tga = self.tgs_info[0]  # Traffic Generator A
        self.tgb = self.tgs_info[1]  # Traffic Generator B
        self.sps = [
            ApMgmGlobals.getApplianceByIndex("fips2a-ec-xs"),
            ApMgmGlobals.getApplianceByIndex("fips2b-ec-xl"),
        ]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wanemsessions = [createWanemCliSession()]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tunnel_names = []

        self.url = lab_credentials.get('ipsla_host')
        self.testbed_eth0_gateway = (lab_credentials.get('ip_2155'))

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

        self.sess = self.spsessions[0]
        self.route_sess = self.tga['tgsess'] # This configured for tga/wanem1 session which needs to configure post routing and forward
        self.init()
        self.skip_errors = True

    def before(self):
        self.createPassthroughTunnel(self.sess, from_ip=self.tb_para['SP1_APPIP'], to_ip=("0.0.0.0"))

    def do_additionalwork(self):
        self.step.genStep("After create IPSLA on wan0, Change label of wan0.")
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        c_ne = [x for x in appliances if x['hostName'].endswith('fips2a-ec-xs')][0]['id']
        c_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % c_ne)
        for rtr in c_deployment['modeIfs']:
            if rtr['devNum'] == "rtr1":
                if rtr['applianceIPs'][0]['label'] == "2":
                    rtr['applianceIPs'][0]['label'] = "1"
                else:
                    rtr['applianceIPs'][0]['label'] = "2"
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % c_ne, c_deployment)

    def checkDownResults(self):
        for i in range(30):
            response = self.sess.execute("show tunnel %s summary" % self.pt_name)
            count = response.count("Down - IP SLA Disabled")
            count1 = response.count("Up - IP SLA Disabled")
            if count == 1 or count1 == 1:
                self.step.genInfo("IP SLA disable the tunnel.")
                return
            else:
                time.sleep(2)
        assert_true(False, 'Disable tunnel failed.')

    def checkUpResults(self):
        for i in range(30):
            response = self.sess.execute("show tunnel %s summary" % self.pt_name)
            count = response.count("Up - Active")
            if count == 1:
                self.step.genInfo("Tunnels resotre to up/active.")
                return
            else:
                time.sleep(2)
        assert_true(False, 'Enable tunnel failed.')

    def after(self):
        self.step.genStep("Revert label of wan0.")
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        c_ne = [x for x in appliances if x['hostName'].endswith('fips2a-ec-xs')][0]['id']
        c_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % c_ne)
        for rtr in c_deployment['modeIfs']:
            if rtr['devNum'] == "rtr1":
                if rtr['applianceIPs'][0]['label'] == "2":
                    rtr['applianceIPs'][0]['label'] = "1"
                else:
                    rtr['applianceIPs'][0]['label'] = "2"
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % c_ne, c_deployment)

    def test_ipsla_http_label_change_wan0_down_distunnel_up_entunnel_FIPS2(self):
        self.systemVxoaIPSLATemp()

