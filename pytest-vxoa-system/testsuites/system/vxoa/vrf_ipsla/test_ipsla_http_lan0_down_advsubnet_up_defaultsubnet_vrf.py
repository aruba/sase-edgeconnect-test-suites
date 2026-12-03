import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.VRF_ipsla,
    pytest.mark.test_ipsla_http_lan0_down_advsubnet_up_defaultsubnet_vrf
]
class TestIpslaHTTPLan0DownAdvSubnetUpDefaultSubnetvrf(SystemVxoaIPSLAVRFHTTPTemp, TestCase):
    """
    VXOA: set monitor type= HTTP Ping, URL =www.XYZ.com , interface =lan0 , { Ka,up threshold,dn threshold ,interval} = defaults, down action= advertise subnets ,up-action=default subnet action
    author: Natasha
    """

    def init(self):
        """
        ip-tracking action DN_ACTION_subnet-adv_4 attributes type=subnet-adv;port-name=lan0
        ip-tracking manager MGR_http-monitor_2 attributes operation=OPR_http-monitor_3;up-action=def-subnet;dn-action=DN_ACTION_subnet-adv_4;interval=30
        ip-tracking operation OPR_http-monitor_3 attributes type=http-monitor;http-monitor-url=www.google.com;http-timeout=5;ka=30;up-thresh=2;dn-thresh=1;port-name=lan0
        """
        self.attributes_type = self.drive_data['attributes_type'][6]
        self.action_port = self.drive_data['action_port'][2]
        self.dn_action = self.drive_data['down_action_http'][0]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][0]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][0]
        self.up_action = self.drive_data['up_action'][0]
        self.monitor_port = self.drive_data['monitor_port'][4]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.pt_name = "pt_test"
        self.sess = self.spsessions[0]

    def before(self):
        self.configNexthopForLan(self.sps[0], eth1_ip=self.tb_para['TGA2-ETH1'], interface_name='lan2')
        self.createTunnels()

    def checkDownResults(self):
        find = False
        for i in range(30):
            response = self.spsessions[1].execute("show subnet learned")
            lines = response.splitlines()
            lines_count = len(lines)
            spa_prefix_len = self.tb_para['ECVA-LAN2'][:-2] + '0/24'
            find = False
            for i in range(lines_count):
                if spa_prefix_len in lines[i].strip():
                    time.sleep(2)
                    find = True
                    break
            if not find:
                return
        assert_true(find, "Subnet %s removed from peer appliance, there is issue." % spa_prefix_len)

    def checkUpResults(self):
        for i in range(30):
            response = self.spsessions[1].execute("show subnet learned")
            lines = response.splitlines()
            lines_count = len(lines)
            find = False
            spa_prefix_len = self.tb_para['ECVA-LAN2'][:-2] + '0/24'
            for i in range(lines_count):
                if spa_prefix_len in lines[i].strip():
                    time.sleep(2)
                    find = True
                    break
            if find:
                continue
            else:
                return
        assert_true(False, "Restore subnet failed")

    def test_ipsla_http_lan0_down_advsubnet_up_defaultsubnet_vrf(self):
        self.systemVxoaIPSLAVRFTemp()


