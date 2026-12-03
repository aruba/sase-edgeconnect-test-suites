import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.VRF_ipsla,
    pytest.mark.test_ipsla_http_lan0_down_dissubnet_up_defaultsubnet_custom_vrf
]
class TestIpslaHTTPLan0DownDisSubnetUpDefaultSubnetCustomvrf(SystemVxoaIPSLAVRFHTTPTemp, TestCase):
    """
    VXOA: set monitor type= HTTP Ping, URL =www.XYZ.com , interface =lan0 , { Ka,up threshold,dn threshold ,interval} = 0/10/10/1, down action= disable subnet sharing, up action =default subnet action
    author: Natasha
    """

    def init(self):
        """

        """
        self.attributes_type = self.drive_data['attributes_type'][2]
        self.action_port = self.drive_data['action_port'][0]
        self.dn_action = self.drive_data['dn_action'][3]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][0]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][0]
        self.up_action = self.drive_data['up_action'][0]
        self.monitor_port = self.drive_data['monitor_port'][4]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.sess = self.spsessions[0]
        self.keep_alive_interval = 1
        self.mark_up_after_x_succeed = 10
        self.mark_down_after_x_Failed = 10
        self.monitor_sampling_interval = 1

    def before(self):
        self.configNexthopForLan(self.sps[0], eth1_ip=self.tb_para['TGA2-ETH1'], interface_name='lan2')
        self.createTunnels()

    def checkDownResults(self):
        for i in range(60):
            response = self.spsessions[1].execute("show subnet learned")
            metric = self.getMetric(response)
            if len(metric) > 0:
                time.sleep(2)
            else:
                self.step.genStep('"disable subnet sharing" works well.')
                return
        assert_true(False, "disable subnet sharing failed")

    def checkUpResults(self):
        for i in range(60):
            response = self.spsessions[1].execute("show subnet learned")
            lines = response.splitlines()
            lines_count = len(lines)
            spa_prefix_len = self.tb_para['ECVA-LAN2'][:-2] + '0/24'
            for i in range(lines_count):
                if spa_prefix_len in lines[i].strip():
                    self.step.genStep("The specified IP %s has been restored to subnet list" % spa_prefix_len)
                    return
            time.sleep(5)
        assert_true(False, "Restore subnet failed")

    def test_ipsla_http_lan0_down_dissubnet_up_defaultsubnet_custom_vrf(self):
        self.systemVxoaIPSLAVRFTemp()
