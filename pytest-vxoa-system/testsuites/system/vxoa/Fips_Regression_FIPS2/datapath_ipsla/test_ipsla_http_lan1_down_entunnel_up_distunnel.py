import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.FIPS_Regression_FIPS2,
    pytest.mark.FIPS_Regression_VRF_FIPS2,
    pytest.mark.test_ipsla_http_lan1_down_entunnel_up_distunnel_FIPS2
]
class TestIpslaHTTPLan1DownEnTunnelUpDisTunnelFIPS2(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-41950: set monitor type= HTTP Ping, URL =www.XYZ.com , interface =lan1 , { Ka,up threshold,dn threshold ,interval} = defaults, down action= enable tunnel ,up-action=disable tunnel
    author: ytan
    """

    def init(self):
        """
        ip-tracking action DN_ACTION_subnet-adv_4 attributes type=tun-up;tun-alias=pt_test
        ip-tracking action UP_ACTION_tun-dn_10 attributes type=tun-dn;tun-alias=pt_test
        ip-tracking manager MGR_http-monitor_2 attributes operation=OPR_http-monitor_3;up-action=UP_ACTION_tun-dn_10;dn-action=DN_ACTION_subnet-adv_4;interval=60
        ip-tracking operation OPR_http-monitor_3 attributes type=http-monitor;http-monitor-url=www.google.com;http-timeout=60;ka=90;up-thresh=2;dn-thresh=3;port-name=lan0
        """
        self.attributes_type = self.drive_data['attributes_type'][5]
        self.action_port = self.drive_data['action_port_http'][4]
        self.dn_action = self.drive_data['up_action_http'][0]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][0]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][0]
        self.up_action = self.drive_data['down_action_http'][0]
        self.monitor_port = self.drive_data['monitor_port_http'][7]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.pt_name = "pt_test"
        self.sess = self.spsessions[1]
        self.route_sess = self.tgb['tgsess']

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tgs_info = createSpecificTgInfos(['tga', 'tgb'], params_match_rule='full')
        self.tga = self.tgs_info[0]  # Traffic Generator A
        self.tgb = self.tgs_info[1]  # Traffic Generator B
        self.sps = [
            ApMgmGlobals.getApplianceByIndex('fips2a-ec-xs'),
            ApMgmGlobals.getApplianceByIndex('fips2b-ec-xl'),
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
        self.http_request_timeout = 30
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

        self.beyond818 = compareApplianceVersion(self.spsessions[1], "8.1.8")
        self.beyond901 = compareApplianceVersion(self.spsessions[1], "9.0.1")
        self.beyond833 = compareApplianceVersion(self.spsessions[1], "8.3.3")

        if self.beyond818:
            self.step.genStep('Starting to test the function of IP SLA.')
        else:
            self.step.genStep('Stoping testing the function of IP SLA because no IP SLA on this version.')
            sys.exit(0)

        self.sess = self.spsessions[1]
        self.route_sess = self.tga[
            'tgsess']  # This configured for tga/wanem1 session which needs to configure post routing and forward
        self.init()
        self.skip_errors = True

    def before(self):
        self.createPassthroughTunnel(self.spsessions[1], from_ip=self.tb_para['ecvb_lan1_ip'], to_ip=("0.0.0.0"))
        self.configNexthopForLan(self.sps[1], eth1_ip=self.tb_para['TG4_DPIP'], interface_name='tlan1')

    def checkDownResults(self):
        for i in range(30):
            self.step.genInfo("Check IPSLA down results.")
            response = self.sess.execute("show tunnel %s summary" % self.pt_name)
            count = response.count("Up - Active")
            if count == 1:
                self.step.genInfo("Tunnels resotre to up/active.")
                return
            else:
                time.sleep(2)
        assert_true(False, 'Enable tunnel failed.')

    def checkUpResults(self):
        for i in range(30):
            self.step.genInfo("Check IPSLA up results.")
            response = self.sess.execute("show tunnel %s summary" % self.pt_name)
            count = response.count("Down - IP SLA Disabled")
            count1 = response.count("Up - IP SLA Disabled")
            if count == 1 or count1 == 1:
                self.step.genInfo("IP SLA disable the tunnel.")
                return
            else:
                time.sleep(2)
        assert_true(False, 'Disable tunnel failed.')

    def test_ipsla_http_lan1_down_entunnel_up_distunnel_FIPS2(self):
        self.systemVxoaIPSLATemp()
