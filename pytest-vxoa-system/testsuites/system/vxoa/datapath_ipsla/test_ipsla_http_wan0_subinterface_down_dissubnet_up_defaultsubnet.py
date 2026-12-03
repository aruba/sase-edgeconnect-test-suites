import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_http,
    pytest.mark.systemtest_vxoa_ipsla_http_common,
    pytest.mark.test_ipsla_http_wan0_subinterface_down_dissubnet_up_defaultsubnet
]
class TestIpslaHTTPWan0SubinterfaceDownDisSubnetUpDefaultSubnet(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-41932: set monitor type= HTTP Ping, URL =www.XYZ.com , interface =wan0:X , { Ka,up threshold,dn threshold ,interval} = defaults, down action= disable subnet sharing, up action =default subnet action
    author: ytan
    """

    def init(self):
        """

        """
        self.attributes_type = self.drive_data['attributes_type'][2]
        self.action_port = self.drive_data['action_port_http'][3]
        self.dn_action = self.drive_data['dn_action'][3]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][0]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][0]
        self.up_action = self.drive_data['up_action'][0]
        self.monitor_port = self.drive_data['monitor_port_http'][3]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.pt_name = "pt_test"
        self.sess = self.spsessions[0]
        self.sub_interface_ip = self.tb_para['vxa-wan0-ip'][:-2] + '12'
        self.sub_interface_subnet = self.tb_para['vxa-wan0-ip'][:-2] + "0/24"
        self.route_sess = self.wanemsessions[0]

    def before(self):
        self.configNexthopForSubLan(self.sps[0], eth1_ip=self.tb_para['wanem1-eth1'], interface_name='wan0')
        #Check if there is tunnel up
        response = self.sess.execute("show tunnel summary")
        count = response.count("Up - Active")
        if count < 1:
            resetTunnel(self.spsessions, self.sps)

    def checkDownResults(self):
        for i in range(20):
            response = self.spsessions[1].execute("show subnet learned")
            metric = self.getMetric(response)
            if len(metric) == 0:
                self.step.genStep('"disable subnet sharing" works well.')
                return
            else:
                time.sleep(2)
        assert_true(False, '"disable subnet sharing" does not work.')

    def checkUpResults(self):
        for i in range(30):
            response = self.spsessions[1].execute("show subnet learned")
            lines = response.splitlines()
            lines_count = len(lines)
            spa_prefix_len = self.tb_para['vxa-wan0-ip'][:-2] + '12/32'
            for i in range(lines_count):
                if spa_prefix_len in lines[i].strip() or self.sub_interface_subnet in lines[i].strip():
                    self.step.genStep("The specified IP %s has been restored to subnet list" % spa_prefix_len)
                    return
            time.sleep(2)
        assert_true(False, "Restore subnet failed")

    def tearDown_Case(self):
        self.unConfigNexthopForSubLan(self.sps[0], eth1_ip=self.tb_para['wanem1-eth1'], interface_name='wan0')

    def test_ipsla_http_wan0_subinterface_down_dissubnet_up_defaultsubnet(self):
        self.systemVxoaIPSLATemp()
