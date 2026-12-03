import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_http,
    pytest.mark.systemtest_vxoa_ipsla_http_mini,
    pytest.mark.test_ipsla_http_lan0_vlaninterface_down_distunnel_up_entunnel
]
class TestIpslaHTTPLan0VlaninterfaceDownDisTunnelUpENTunnel(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-41875: set monitor type= HTTP Ping, URL =www.XYZ.com , interface =lan0.X , { Ka,up threshold,dn threshold ,interval} = defaults, down action= disable tunnel ,up-action=enable tunnel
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
        self.action_port = self.drive_data['action_port_http'][0]
        self.dn_action = self.drive_data['down_action_http'][0]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][0]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][0]
        self.up_action = self.drive_data['up_action_http'][0]
        self.monitor_port = self.drive_data['monitor_port_http'][0]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.pt_name = "test_pt"
        self.sess = self.spsessions[0]
        self.vlan_interface_ip = self.tb_para['vxa-lan0-vlan-ip']

    def before(self):
        self.createPassthroughTunnel(self.spsessions[0], from_ip=self.tb_para['vxa-lan0-ip'], to_ip="0.0.0.0")
        self.configNexthopForVLan(self.sps[0], eth1_ip=self.tb_para['tga1-eth1-vlan-ip'], interface_name='lan0')
        #self.createPassthroughTunnel(self.spsessions[0], from_ip=self.tb_para['vxa-lan0-ip'], to_ip=self.tb_para['tga1-eth1'])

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
        self.unConfigNexthopForVLan(self.sps[0], eth1_ip=self.tb_para['tga1-eth1-vlan-ip'], interface_name='lan0')

    def test_ipsla_http_lan0_vlaninterface_down_distunnel_up_entunnel(self):
        self.systemVxoaIPSLATemp()
