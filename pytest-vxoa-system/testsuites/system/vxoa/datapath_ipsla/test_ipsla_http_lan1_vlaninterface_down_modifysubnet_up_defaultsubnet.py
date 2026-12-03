import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_http,
    pytest.mark.systemtest_vxoa_ipsla_http_common,
    pytest.mark.test_ipsla_http_lan1_vlaninterface_down_modifysubnet_up_defaultsubnet
]
class TestIpslaHTTPLan1VlaninterfaceDownModifySubnetUpDefaultSubnet(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-41963: set monitor type= HTTP Ping, URL =www.XYZ.com , interface =lan1.X , { Ka,up threshold,dn threshold ,interval} = defaults, down action= modify subnet metric, up-action =default subnet action
    author: ytan
    """

    def init(self):
        """

        """
        self.attributes_type = self.drive_data['attributes_type'][1]
        self.action_port = self.drive_data['action_port_http'][5]
        self.dn_action = self.drive_data['dn_action'][2]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][0]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][0]
        self.up_action = self.drive_data['up_action'][0]
        self.monitor_port = self.drive_data['monitor_port_http'][5]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.sess = self.spsessions[0]
        self.delta = 8
        self.vlan_interface_ip = self.tb_para['vxa-lan1-vlan-ip']
        self.route_sess = self.tga2['tgsess']

    def before(self):
        self.configNexthopForVLan(self.sps[0], eth1_ip=self.tb_para['tga2-eth1-vlan-ip'], interface_name='lan1')
        #Check if there is tunnel up
        response = self.sess.execute("show tunnel summary")
        count = response.count("Up - Active")
        if count < 1:
            resetTunnel(self.spsessions, self.sps)

    def checkDownResults(self):
        response = self.spsessions[1].execute("show subnet learned")
        metric = re.findall(r'\d+.*?:.*?(\d+)', response)
        for i in range(len(metric)):
            metric_current = self.metric_default + self.delta
            if int(metric[i]) != metric_current:
                assert_true(False, '"modify subnet metric" does not work.')

        self.step.genStep('"modify subnet metric" works well.')

    def checkUpResults(self):
        response = self.spsessions[1].execute("show subnet learned")
        metric = re.findall(r'\d+.*?:.*?(\d+)', response)
        for i in range(len(metric)):
            metric_current = self.metric_default
            if int(metric[i]) != metric_current:
                assert_true(False, '"modify subnet metric" is not restored.')

        self.step.genStep('subnet metric is restored, "modify subnet metric" works well.')

    def tearDown_Case(self):
        self.unConfigNexthopForVLan(self.sps[0], eth1_ip=self.tb_para['tga2-eth1-vlan-ip'], interface_name='lan1')

    def test_ipsla_http_lan1_vlaninterface_down_modifysubnet_up_defaultsubnet(self):
        self.systemVxoaIPSLATemp()
