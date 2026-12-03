import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_http,
    pytest.mark.systemtest_vxoa_ipsla_http_common,
    pytest.mark.test_ipsla_http_wan0_down_distunnel_up_entunnel_ipsec
]
class TestIpslaHTTPWan0DownDisTunnelUpENTunnelIpsec(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-42031: HTTP ping with passthrough IPSEC tunnel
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
        self.action_port = self.drive_data['action_port'][1]
        self.dn_action = self.drive_data['down_action_http'][0]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][0]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][0]
        self.up_action = self.drive_data['up_action_http'][0]
        self.monitor_port = self.drive_data['monitor_port'][1]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.pt_name = "test_pt"
        self.sess = self.spsessions[0]
        self.route_sess = self.wanemsessions[0]

    def before(self):
        self.createPassthroughTunnel(self.spsessions[0], from_ip=self.tb_para['vxa-wan0-ip'], to_ip=self.tb_para['vxb-wan0-ip'])
        self.createPassthroughTunnel(self.spsessions[1], from_ip=self.tb_para['vxb-wan0-ip'], to_ip=self.tb_para['vxa-wan0-ip'])
        time.sleep(5)

        for i in range(10):
            response = self.spsessions[0].execute("show tunnel %s summary" % self.pt_name)
            count = response.count("Up - Active")
            if count == 1:
                self.step.genInfo("Passthrough tunnels are created and up/active.")
                return
            else:
                time.sleep(5)
        assert_true(False, 'The passthrough tunnel is not UP.')

    def createPassthroughTunnel(self, sess, from_ip="", to_ip=""):
        self.step.genStep('Create Passthrough Tunnel on appliance')
        sess.execute('no interface tunnel %s' % self.pt_name)
        sess.execute('interface tunnel %s create %s %s 32 auto ipsec_ip' % (self.pt_name, from_ip, to_ip))
        sess.execute('interface tunnel %s admin up' % self.pt_name)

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

    def tearDown_Case(self):
        self.spsessions[0].execute('no interface tunnel %s' % self.pt_name)
        self.spsessions[1].execute('no interface tunnel %s' % self.pt_name)

    def test_ipsla_http_wan0_down_distunnel_up_entunnel_ipsec(self):
        self.systemVxoaIPSLATemp()
