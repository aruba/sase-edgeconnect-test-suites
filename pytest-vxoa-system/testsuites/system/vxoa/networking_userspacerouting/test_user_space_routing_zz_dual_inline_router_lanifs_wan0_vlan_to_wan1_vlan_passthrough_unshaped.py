import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_mini,
    pytest.mark.test_user_space_routing_zz_dual_inline_router_lanifs_wan0_vlan_to_wan1_vlan_passthrough_unshaped
]
class TestUserSpaceRoutingDualInlineRouterLanifsWan0VlanToWan1VlanPassthroughUnshaped(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-46138: Dual Inline Router Mode - WAN0 Vlan(LAN-IF) to WAN1 Vlan(LAN-IF) - Pass-through Unshaped

    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxc1']
        self.tgs_name = ['tgc4', 'tgc5']
        self.vrs_name = ['VR17', 'VR18']
        self.wan_nh = self.tb_params['VR18-G1-VLAN-IP']
        self.lan_nh = self.tb_params['VR17-G1-VLAN-IP']
        self.lan0_vlan = self.tb_params['vxc1-lan0-vlan-ip']
        self.lan0_vlan_id = self.tb_params['vxc1-lan0-vlan-id']
        self.lan1_vlan = self.tb_params['vxc1-lan1-vlan-ip']
        self.lan1_vlan_id = self.tb_params['vxc1-lan1-vlan-id']
        self.def_wan_routing = 'pass-through-unshaped (nexthop_%s_wan1.%s)' % (self.wan_nh, self.lan1_vlan_id)
        self.def_lan_routing = 'nexthop_%s_wan0.%s' % (self.lan_nh, self.lan0_vlan_id)

    def test_user_space_routing_zz_dual_inline_router_lanifs_wan0_vlan_to_wan1_vlan_passthrough_unshaped(self):
        self.systemVxoaUserSpaceRoutingLanToLanPassthroughUnshapedTemp()

    def changeDeployment(self):
        self.step.genStep("Create vlan interface to wan0, vlan interface to wan1.")
        self.spsessions[0].execute('system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan %s' % (self.lan0_vlan, self.lan0_vlan_id))
        self.spsessions[0].execute('system router rtr2 ip %s /24 nexthop 0.0.0.0 vlan %s' % (self.lan1_vlan, self.lan1_vlan_id))
        self.configVrRoutes(self.vrs[0]['vr_sess'], self.tgs[1]['datapath_ip']+"/32", add=False)
        self.configVrRoutes(self.vrs[0]['vr_sess'], self.tgs[1]['datapath_ip']+"/32", self.lan0_vlan)
        self.configVrRoutes(self.vrs[1]['vr_sess'], self.tgs[0]['datapath_ip']+"/32", add=False)
        self.configVrRoutes(self.vrs[1]['vr_sess'], self.tgs[0]['datapath_ip']+"/32", self.lan1_vlan)

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = ["no system router rtr1", "no system router rtr2"] + [x for x in self.drive_data['wan_as_lanif_cmd'] if 'rtr1' in x or 'rtr2' in x]
        for cmd in cmds: self.spsessions[0].execute(cmd)

    def restore(self):
        self.configVrRoutes(self.vrs[0]['vr_sess'], self.tgs[1]['datapath_ip']+"/32", add=False)
        self.configVrRoutes(self.vrs[1]['vr_sess'], self.tgs[0]['datapath_ip']+"/32", add=False)

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.tgs[0]['datapath_ip'], self.lan_nh)) #LAN side route
        self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.tgs[1]['datapath_ip'], self.wan_nh)) #WAN side route
        time.sleep(3)