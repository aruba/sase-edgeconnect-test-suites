import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_http,
    pytest.mark.systemtest_vxoa_ipsla_http_common,
    pytest.mark.test_ipsla_http_lan1_vlaninterface_down_dissubnet_up_defaultsubnet
]
class TestIpslaHTTPLan1VlaninterfaceDownDisSubnetUpDefaultSubnet(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-41962: set monitor type= HTTP Ping, URL =www.XYZ.com , interface =lan1.X , { Ka,up threshold,dn threshold ,interval} = defaults, down action= disable subnet sharing, up action =default subnet action
    author: ytan
    """

    def init(self):
        """

        """
        self.attributes_type = self.drive_data['attributes_type'][2]
        self.action_port = self.drive_data['action_port_http'][5]
        self.dn_action = self.drive_data['dn_action'][3]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][0]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][0]
        self.up_action = self.drive_data['up_action'][0]
        self.monitor_port = self.drive_data['monitor_port_http'][5]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.pt_name = "pt_test"
        self.sess = self.spsessions[0]
        self.vlan_interface_ip = self.tb_para['vxa-lan1-vlan-ip']
        self.vlan_interface_subnet = (lab_credentials.get('ip_1087') + "/24")
        self.route_sess = self.tga2['tgsess']

    def before(self):
        self.configNexthopForVLan(self.sps[0], eth1_ip=self.tb_para['tga2-eth1-vlan-ip'], interface_name='lan1')
        #Check if there is tunnel up
        response = self.sess.execute("show tunnel summary")
        count = response.count("Up - Active")
        if count < 1:
            resetTunnel(self.spsessions, self.sps)
            self.tCli.verifyTunnelsUpCount(self.spsessions[0], 2)

    def checkDownResults(self):
        for i in range(60):
            response = self.spsessions[1].execute("show subnet learned")
            metric = self.getMetric(response)
            if len(metric) == 0:
                self.step.genStep('"disable subnet sharing" works well.')
                return
            else:
                time.sleep(2)
        assert_true(False, '"disable subnet sharing" does not work.')

    def checkUpResults(self):
        for i in range(60):
            response = self.spsessions[1].execute("show subnet")
            lines = response.splitlines()
            lines_count = len(lines)
            spa_prefix_len = self.tb_para['vxa-lan1-vlan-ip'] + '/32'
            for i in range(lines_count):
                if spa_prefix_len in lines[i].strip() or self.vlan_interface_subnet in lines[i].strip():
                    self.step.genStep("The specified IP %s has been restored to subnet list" % spa_prefix_len)
                    return
            time.sleep(2)
        assert_true(False, "Restore subnet failed")

    def tearDown_Case(self):
        self.unConfigNexthopForVLan(self.sps[0], eth1_ip=self.tb_para['tga2-eth1-vlan-ip'], interface_name='lan1')

    def test_ipsla_http_lan1_vlaninterface_down_dissubnet_up_defaultsubnet(self):
        self.systemVxoaIPSLATemp()
