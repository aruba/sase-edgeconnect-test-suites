import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr_core,
    pytest.mark.networking_userspacerouting,
    pytest.mark.test_user_space_routing_core_ilrm_functionality_tagged_vlan_lan0_untagged_vlan_lan1
]
class TestUserSpaceRoutingCoreIlrmFunctionalityTaggedVlanLan0UntaggedVlanLan1(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-43380: ILRM, configure tagged vlan only on lan0 & untagged vlan on lan1; verify functionality.
    author: yizhang
    """

    def init(self):
        self.sps_name = ['c1']

    def test_user_space_routing_core_ilrm_functionality_tagged_vlan_lan0_untagged_vlan_lan1(self):
        self.changeDeployment()
        self.step.genStep("Verify appliance inserts default routes appropriately for tagged/untagged vlans interfaces.")
        self.verifySubnetUP('default', self.tb_params['VR17-G1-VLAN-IP'])
        self.verifySubnetUP('default', self.tb_params['VR18-G1'])

    def changeDeployment(self):
        self.spsessions[0].execute("no system router rtr1")
        self.spsessions[0].execute("no system router rtr2")
        self.spsessions[0].execute("system router rtr1 create interface lan0 lan")
        self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop %s vlan %s" % (self.tb_params['vxc1-lan0-vlan-ip'], self.tb_params['VR17-G1-VLAN-IP'], self.tb_params['vxc1-lan0-vlan-id']))
        self.spsessions[0].execute("system router rtr2 create interface lan1 lan")
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan 0" % (self.tb_params['vxc1-lan1-ip'], self.tb_params['VR18-G1']))

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = ["no system router rtr1", "no system router rtr2"] + [x for x in self.sps[0]['init_script'].splitlines() if 'rtr1' in x or 'rtr2' in x]
        for cmd in cmds: self.spsessions[0].execute(cmd)