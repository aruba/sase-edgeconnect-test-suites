import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_http,
    pytest.mark.systemtest_vxoa_ipsla_http_common,
    pytest.mark.test_ipsla_http_wan0_matrix_ip_down_advsubnet_up_defaultsubnet_30
]
class TestIpslaHTTPWan0MatrixIPDownAdvSubnetUpDefaultSubnet(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-42013: complete matrix for  HTTP Ping,ip-URL=www.XYZ.com;select-interface=wan0;interval=30 sec
    author: ytan
    """

    def init(self):
        """
        ip-tracking action DN_ACTION_subnet-adv_4 attributes type=subnet-adv;port-name=wan0
        ip-tracking manager MGR_http-monitor_2 attributes operation=OPR_http-monitor_3;up-action=def-subnet;dn-action=DN_ACTION_subnet-adv_4;interval=30
        ip-tracking operation OPR_http-monitor_3 attributes type=http-monitor;http-monitor-url=www.google.com;http-timeout=5;ka=30;up-thresh=2;dn-thresh=1;port-name=wan0
        """
        self.attributes_type = self.drive_data['attributes_type'][6]
        self.action_port = self.drive_data['action_port'][1]
        self.dn_action = self.drive_data['down_action_http'][0]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][0]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][0]
        self.up_action = self.drive_data['up_action'][0]
        self.monitor_port = self.drive_data['monitor_port'][1]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.pt_name = "pt_test"
        self.sess = self.spsessions[0]
        self.keep_alive_interval = 30
        self.mark_up_after_x_succeed = 2
        self.mark_down_after_x_Failed = 2
        self.monitor_sampling_interval = 30
        #It is not reasonable to configure http server on lan side when use wan0 monitor: VXOA-48582: IPSLA HTTP configures web server on lan site doesn't work on Yocto image
        self.url = (lab_credentials.get('ip_1076'))
        self.route_sess = self.wanemsessions[0]

    def before(self):
        #Check if there is tunnel up
        response = self.sess.execute("show tunnel summary")
        count = response.count("Up - Active")
        if count < 1:
            resetTunnel(self.spsessions, self.sps)

        self.step.genInfo("Before testing, show subnet learned.")
        response = self.spsessions[1].execute("show subnet learned")

    def checkDownResults(self):
        for i in range(60):
            response = self.spsessions[1].execute("show subnet learned")
            lines = response.splitlines()
            lines_count = len(lines)
            spa_prefix_len = self.tb_para['vxa-wan0-ip'][:-2] + '0/24'
            find = False
            for i in range(lines_count):
                if spa_prefix_len in lines[i].strip():
                    find = True
                    time.sleep(2)
                    break
            if find:
                self.step.genStep("The specified IP %s is in subnet list, good to go." % spa_prefix_len)
                return
        assert_true(False, "Subnet %s not removed from peer appliance." % spa_prefix_len)

    def checkUpResults(self):
        for i in range(60):
            response = self.spsessions[1].execute("show subnet learned")
            lines = response.splitlines()
            lines_count = len(lines)
            found = False
            spa_prefix_len = self.tb_para['vxa-wan0-ip'][:-2] + '0/24'
            for i in range(lines_count):
                if spa_prefix_len in lines[i].strip():
                    found = True
                    break
            if found:
                time.sleep(2)
            else:
                self.step.genStep("The specified IP %s is not in subnet list, good to go." % spa_prefix_len)
                return
        self.step.genStep("The specified IP %s is in subnet list, there is issue." % spa_prefix_len)
        assert_true(False, "Restore subnet failed")

    def test_ipsla_http_wan0_matrix_ip_down_advsubnet_up_defaultsubnet_30(self):
        self.systemVxoaIPSLATemp()

    def tearDown_Case(self):
        self.reboot()

    def configureRoute(self, status=True):
        if status:
            self.route_sess.execute("service httpd start")
        else:
            self.route_sess.execute("service httpd stop")
