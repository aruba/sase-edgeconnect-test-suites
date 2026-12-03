import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr_core,
    pytest.mark.networking_userspacerouting,
    pytest.mark.test_user_space_routing_core_ilrm_ttl_passthrough_inter_vlan
]
class TestUserSpaceRoutingCoreIlrmTtlPassthroughInterVlan(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-39254: ILRM, route PT traffic on LAN (Inter VLAN routing, etc);
    verify the TTL value in IP header decrement by 1 when appliance routes between VLANs.
    author: yizhang
    """

    def init(self):
        self.sps_name = ['c1']
        self.tgs_name = ['tgc4', 'tgc1']
        self.vrs_name = ['VR14', 'VR17']
        self.ttl = random.randint(5, 100)
        self.ttl_decrement = 2

    def test_user_space_routing_core_ilrm_ttl_passthrough_inter_vlan(self):
        self.systemVxoaUserSpaceRoutingCoreTtlTemp()

    def setParamsForTcpdump(self):
        self.tcpdump_ip = self.tgs[1]['datapath_ip']
        self.tcpdump_sess = self.vrs[0]['vr_sess']
        self.tcpdump_intf = 'eth1'

    def changeDeployment(self):
        self.step.genStep("Create VLAN interfaces lan0.x and wan0.x.")
        self.spsessions[0].execute('no system router rtr1')
        self.spsessions[0].execute('no system router rtr3')
        self.spsessions[0].execute('system router rtr1 create interface lan0 lan')
        self.spsessions[0].execute('system router rtr3 create interface wan0 wan')
        self.spsessions[0].execute('system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan %s' % (self.tb_params['vxc1-lan0-vlan-ip'], self.tb_params['vxc1-lan0-vlan-id']))
        self.spsessions[0].execute('system router rtr3 ip %s /24 nexthop %s vlan %s' % (self.tb_params['vxc1-wan0-vlan-ip'], self.tb_params['VR14-G2-VLAN-IP'], self.tb_params['vxc1-wan0-vlan-id']))
        time.sleep(10)

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = ["no system router rtr1", "no system router rtr3"] + [x for x in self.sps[0]['init_script'].splitlines() if 'rtr1' in x or 'rtr3' in x]
        for cmd in cmds: self.spsessions[0].execute(cmd)

    def createRoutePolicy(self):
        self.step.genStep("Create a route policy to navigate flow into pass-through.")
        self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.priority, self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']))
        self.spsessions[0].execute("route-map map1 %s set pass-through shaped" % self.priority)

    def before(self):
        self.configVrRoutes(self.vrs[0]['vr_sess'], self.tgs[0]['datapath_ip']+'/32', add=False)
        self.configVrRoutes(self.vrs[0]['vr_sess'], self.tgs[0]['datapath_ip']+'/32', self.tb_params['vxc1-wan0-vlan-ip'], True)
        self.configVrRoutes(self.vrs[1]['vr_sess'], self.tgs[1]['datapath_ip']+'/32', add=False)
        self.configVrRoutes(self.vrs[1]['vr_sess'], self.tgs[1]['datapath_ip']+'/32', self.tb_params['vxc1-lan0-vlan-ip'], True)

    def restore(self):
        self.configVrRoutes(self.vrs[0]['vr_sess'], self.tgs[0]['datapath_ip']+'/32', add=False)
        self.configVrRoutes(self.vrs[1]['vr_sess'], self.tgs[1]['datapath_ip']+'/32', add=False)