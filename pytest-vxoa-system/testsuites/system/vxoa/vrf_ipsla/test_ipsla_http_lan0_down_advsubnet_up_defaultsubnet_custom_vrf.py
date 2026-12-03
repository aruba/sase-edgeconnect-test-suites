import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.VRF_ipsla,
    pytest.mark.test_ipsla_http_lan0_down_advsubnet_up_defaultsubnet_custom_vrf
]
class TestIpslaHTTPLan0DownAdvSubnetUpDefaultSubnetCustomvrf(SystemVxoaIPSLAVRFHTTPTemp, SystemVxoaVRFTemp,TestCase):
    """
    VXOA: set monitor type= HTTP Ping, URL =www.XYZ.com , interface =lan0 , { Ka,up threshold,dn threshold ,interval} = 0/10/10/1, down action= advertise subnets ,up-action=default subnet action
    author: Natasha
    """

    def init(self):
        """
        ip-tracking action DN_ACTION_subnet-adv_4 attributes type=subnet-adv;port-name=lan0
        ip-tracking manager MGR_http-monitor_2 attributes operation=OPR_http-monitor_3;up-action=def-subnet;dn-action=DN_ACTION_subnet-adv_4;interval=30
        ip-tracking operation OPR_http-monitor_3 attributes type=http-monitor;http-monitor-url=www.google.com;http-timeout=5;ka=30;up-thresh=2;dn-thresh=1;port-name=lan0
        """
        self.attributes_type = self.drive_data['attributes_type'][6]
        self.action_port = self.drive_data['action_port'][0]
        self.dn_action = self.drive_data['down_action_http'][0]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][0]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][0]
        self.up_action = self.drive_data['up_action'][0]
        self.monitor_port = self.drive_data['monitor_port'][4]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.pt_name = "pt_test"
        self.sess = self.spsessions[0]
        self.keep_alive_interval = 1
        self.mark_up_after_x_succeed = 10
        self.mark_down_after_x_Failed = 10
        self.monitor_sampling_interval = 1

        self.vrf_init()
        self.interface = [[self.drive_data["apply_vrf_interface"][2]], [self.drive_data["apply_vrf_interface"][0]]]
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Red"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Red"], zones=["Default"])



    def before(self):
        self.configNexthopForLan(self.sps[0], eth1_ip=self.tb_para['TGA2-ETH1'], interface_name='lan2')
        self.createTunnels()

    def checkDownResults(self):
        response = self.spsessions[1].execute("show subnet")
        lines = response.splitlines()
        lines_count = len(lines)
        spa_prefix_len = self.tb_para['ECVA-LAN0'][:-2] + '0/24'
        find = False
        for i in range(lines_count):
            if spa_prefix_len in lines[i].strip():
                find = True
                self.step.genStep("IP SLA rule doesn't work")
            else:
                continue
        assert_true(find, "Subnet %s removed from peer appliance, there is issue." % spa_prefix_len)

    def checkUpResults(self):
        response = self.spsessions[1].execute("show subnet")
        lines = response.splitlines()
        lines_count = len(lines)
        spa_prefix_len = self.tb_para['ECVA-LAN0'][:-2] + '0/24'
        for i in range(lines_count):
            if spa_prefix_len in lines[i].strip():
                self.step.genStep("The specified IP %s is in subnet list, there is issue." % spa_prefix_len)
                assert_true(False, "Restore subnet failed")

    def test_ipsla_http_lan0_down_advsubnet_up_defaultsubnet_custom_vrf(self):
        self.systemVxoaIPSLAVRFTemp()


    def tearDown_Case(self):
        self.route_sess.execute("ifconfig eth1 up")
        if hasattr(self, "pt_name"):
            self.deletePassthroughTunnel()
        for i, sess in enumerate(self.spsessions):
            self.step.genStep('Delete Tunnel on appliance')
            self.sess.execute('no interface tunnel %s' % self.tunnel_names)
            time.sleep(2)
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Default"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Default"], zones=["Default"])
        deleteTunnel([self.spsessions[1], self.spsessions[0]], wait_time=15)