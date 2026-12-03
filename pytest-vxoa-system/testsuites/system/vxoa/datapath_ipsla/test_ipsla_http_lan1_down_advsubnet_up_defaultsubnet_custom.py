import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_http,
    pytest.mark.systemtest_vxoa_ipsla_http_common,
    pytest.mark.test_ipsla_http_lan1_down_advsubnet_up_defaultsubnet_custom
]
class TestIpslaHTTPLan1DownAdvSubnetUpDefaultSubnetCustom(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-41981: set monitor type= HTTP Ping, URL =www.XYZ.com , interface =lan1 , { Ka,up threshold,dn threshold ,interval} = 0/10/10/1, down action= advertise subnets ,up-action=default subnet action
    author: ytan
    """

    def init(self):
        """
        ip-tracking action DN_ACTION_subnet-adv_4 attributes type=subnet-adv;port-name=lan1
        ip-tracking manager MGR_http-monitor_2 attributes operation=OPR_http-monitor_3;up-action=def-subnet;dn-action=DN_ACTION_subnet-adv_4;interval=30
        ip-tracking operation OPR_http-monitor_3 attributes type=http-monitor;http-monitor-url=www.google.com;http-timeout=5;ka=30;up-thresh=2;dn-thresh=1;port-name=lan0
        """
        self.attributes_type = self.drive_data['attributes_type'][6]
        self.action_port = self.drive_data['action_port_http'][4]
        self.dn_action = self.drive_data['down_action_http'][0]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][0]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][0]
        self.up_action = self.drive_data['up_action'][0]
        self.monitor_port = self.drive_data['monitor_port_http'][4]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.pt_name = "pt_test"
        self.sess = self.spsessions[0]
        self.route_sess = self.tga2['tgsess']
        self.keep_alive_interval = 1
        self.mark_up_after_x_succeed = 10
        self.mark_down_after_x_Failed = 10
        self.monitor_sampling_interval = 1

    def before(self):
        self.configNexthopForLan(self.sps[0], eth1_ip=self.tb_para['tga2-eth1'], interface_name='lan1')
        #Check if there is tunnel up
        response = self.sess.execute("show tunnel summary")
        count = response.count("Up - Active")
        if count < 1:
            resetTunnel(self.spsessions, self.sps)

    def checkDownResults(self):
        find = False
        for i in range(30):
            response = self.spsessions[1].execute("show subnet learned")
            lines = response.splitlines()
            lines_count = len(lines)
            spa_prefix_len = self.tb_para['vxa-lan1-ip'][:-2] + '0/24'
            find = False
            for i in range(lines_count):
                if spa_prefix_len in lines[i].strip():
                    find = True
                    break
            if find:
                break
            else:
                time.sleep(5)
        assert_true(find, "Subnet %s removed from peer appliance, there is issue." % spa_prefix_len)

    def checkUpResults(self):
        find = False
        for i in range(30):
            find = False
            response = self.spsessions[1].execute("show subnet")
            lines = response.splitlines()
            lines_count = len(lines)
            spa_prefix_len = self.tb_para['vxa-lan1-ip'][:-2] + '0/24'
            for i in range(lines_count):
                if spa_prefix_len in lines[i].strip():
                    find = True
                    break
            if find:
                time.sleep(5)
            else:
                self.step.genStep("IP SLA rule up works")
                return
        assert_true(False, "Restore subnet failed")

    def test_ipsla_http_lan1_down_advsubnet_up_defaultsubnet_custom(self):
        self.systemVxoaIPSLATemp()

    def tearDown_Case(self):
        self.reboot()
