import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_http,
    pytest.mark.systemtest_vxoa_ipsla_http_common,
    pytest.mark.test_ipsla_http_mgmt0_down_entunnel_up_distunnel
]
class TestIpslaHTTPMgmt0DownEnTunnelUpDisTunnel(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-41990: set monitor type= HTTP Ping, URL =www.XYZ.com , interface =mgmt0 , { Ka,up threshold,dn threshold ,interval} = defaults, down action= enable tunnel ,up-action=disable tunnel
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
        self.action_port = self.drive_data['action_port'][1]
        self.dn_action = self.drive_data['up_action_http'][0]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][0]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][0]
        self.up_action = self.drive_data['down_action_http'][0]
        self.monitor_port = self.drive_data['monitor_port'][2]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.pt_name = "pt_test"
        self.sess = self.spsessions[0]

    def before(self):
        # Check if host-ip configured on appliance
        applianceCliToShell(self.sess)
        output = self.sess.execute("cat /etc/hosts")
        if "www.tgaaswebserver.com" in output:
            pass
        else:
            self.step.genStep("Modify appliance /etc/hosts file.")
            self.sess.execute("echo '%s www.tgaaswebserver.com' >> /etc/hosts" % self.tga['mgmt_addr'])
            self.sess.execute("cat /etc/hosts")

        self.url = 'www.tgaaswebserver.com'
        applianceShellToCli(self.sess)

        self.createPassthroughTunnel(self.spsessions[0], from_ip=self.tb_para['vxa-wan0-ip'], to_ip="0.0.0.0")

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

    def configureRoute(self, status=True):
        if status:
            self.route_sess.execute("service httpd start")
        else:
            self.route_sess.execute("service httpd stop")

    def test_ipsla_http_mgmt0_down_entunnel_up_distunnel(self):
        self.systemVxoaIPSLATemp()
