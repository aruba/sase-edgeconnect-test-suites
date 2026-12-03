import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_http,
    pytest.mark.systemtest_vxoa_ipsla_http_mini,
    pytest.mark.test_ipsla_http_lan0_down_dissubnet_up_defaultsubnet
]
class TestIpslaHTTPLan0DownDisSubnetUpDefaultSubnet(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-41868: set monitor type= HTTP Ping, URL =www.XYZ.com , interface =lan0 , { Ka,up threshold,dn threshold ,interval} = defaults, down action= disable subnet sharing, up action =default subnet action
    author: ytan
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
        self.monitor_port = self.drive_data['monitor_port'][0]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.pt_name = "pt_test"
        self.testbed_eth0_gateway = (lab_credentials.get('ip_0509'))
        self.sess = self.spsessions[0]

    def before(self):
        self.configNexthopForLan(self.sps[0], eth1_ip=self.tb_para['tga1-eth1'], interface_name='lan0')
        #Check if there is tunnel up
        response = self.sess.execute("show tunnel summary")
        count = response.count("Up - ")
        if count < 1:
            resetTunnel(self.spsessions, self.sps)

    def checkDownResults(self):
        for i in range(20):
            response = self.spsessions[1].execute("show subnet learned")
            metric = re.findall(r'(?:\d{1,3}\.)+(?:\d{1,3})', response)
            if metric:
                time.sleep(2)
            else:
                self.step.genStep('"disable subnet sharing" works well.')
                return
        assert_true(False, '"disable subnet sharing" does not work.')

    def checkUpResults(self):
        for i in range(20):
            response = self.spsessions[1].execute("show subnet learned")
            lines = response.splitlines()
            lines_count = len(lines)
            spa_prefix_len = self.tb_para['vxa-lan0-ip'][:-2] + '0/24'
            for i in range(lines_count):
                if spa_prefix_len in lines[i].strip():
                    self.step.genStep("The specified IP %s has been restored to subnet list" % spa_prefix_len)
                    return
            time.sleep(2)
        assert_true(False, "Restore subnet failed")

    def test_ipsla_http_lan0_down_dissubnet_up_defaultsubnet(self):
        self.systemVxoaIPSLATemp()
