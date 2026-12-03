import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr_core,
    pytest.mark.networking_userspacerouting,
    pytest.mark.test_user_space_routing_core_router_functionality_tagged_vlan_wan0
]
class TestUserSpaceRoutingCoreRouterFunctionalityTaggedVlanWan0(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-43381: Router, configure tagged vlan only on wan0 and verify functionality.
    author: yizhang
    """

    def init(self):
        self.sps_name = ['a1']

    def test_user_space_routing_core_router_functionality_tagged_vlan_wan0(self):
        self.changeDeployment()
        self.step.genStep("Verify appliance inserts default routes appropriately for tagged/untagged vlans interfaces.")
        self.verifySubnetUP('default', self.tb_params['VR1-G2-VLAN-IP'])

    def changeDeployment(self):
        self.spsessions[0].execute("no system router rtr1")
        self.spsessions[0].execute("system router rtr1 create interface wan0 both")
        self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop %s vlan %s" % (self.tb_params['vxa1-wan0-vlan-ip'], self.tb_params['VR1-G2-VLAN-IP'], self.tb_params['vxa1-wan0-vlan-id']))

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = ["no system router rtr1"] + [x for x in self.sps[0]['init_script'].splitlines() if 'rtr1' in x]
        for cmd in cmds: self.spsessions[0].execute(cmd)