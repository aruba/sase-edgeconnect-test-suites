import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_bridge_lan1_to_wan1_tunnel_vlan
]
class TestIPV6DualBridgeLan1toWan1TunnelVlan(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-38996: Dual Brige - LAN1 to WAN1 - Tunnel- VLAN - IPv6
    author: Roxanne
    """
    def init(self):
        self.sps_name = ['vxb1', 'vxa1']
        self.tgs_name = ['tgb5', 'tga3']
        self.vrs_name = ['VR9', 'VR12']
        self.tg_sub = re.findall(r'.*::', self.tb_params['tgb5-eth1'])[0]
        self.nexthop = self.tb_params['VR12-G1-VLAN-IP']
        self.wan_nh = self.tb_params['VR9-G2-VLAN-IP']
        self.wan_ips = [self.tb_params['vxb1-bvi1-vlan-ip'], self.tb_params['vxa1-wan1-ip']]
        #self.def_lan_routing = 'BRIDGE'

        self.def_lan_routing = 'nexthop_%s_bvi1.%s' % (self.nexthop, self.tb_params['vxb1-bvi1-vlan-id'])
        self.wan_subnet = re.findall(r'.*::', self.tb_params['tga3-eth1'])[0]
        self.skip_errors = True

    def test_ipv6_dual_bridge_lan1_to_wan1_tunnel_vlan(self):
        self.systemVxoaIPv6TunnelTemp()

    def before(self):
        self.step.genStep("Configure %s default router." % self.vrs_name[0])
        self.confVrRoute(self.vrs[0]['vr_sess'], self.tg_sub+"/64", self.nexthop, self.tb_params['VR12-G1'])
        self.step.genStep("Configure %s default router." % self.vrs_name[1])
        self.confVrRoute(self.vrs[1]['vr_sess'], '::/0', self.wan_nh, self.tb_params['VR9-G2'])

    def changeDeployment(self):
        self.step.genStep("Create VLAN interfaces bvi1.x.")
        interfaces = [[[self.tb_params['vxb1-bvi0-ip'], None, self.tb_params['VR8-G2']]],
                      [[self.tb_params['vxb1-bvi1-vlan-ip'], self.tb_params['vxb1-bvi1-vlan-id'], self.wan_nh]]]
        self.step.genInfo(interfaces)
        postDeploymentByRestURL("bridge", interfaces, 64, self.sps[0])
        self.spsessions[0] = ApplianceSession(self.sps[0])

    def restoreDeployment(self):
        self.step.genStep("Restore %s default router." % self.vrs_name[0])
        self.confVrRoute(self.vrs[0]['vr_sess'], self.tg_sub+"/64", self.tb_params['VR12-G1'], self.nexthop)
        self.step.genStep("Restore %s default router." % self.vrs_name[1])
        self.confVrRoute(self.vrs[1]['vr_sess'], '::/0', self.tb_params['VR9-G2'], self.wan_nh)

    def restore(self):
        self.step.genStep("Restore appliance deployment.")
        interfaces_keep = [[[self.tb_params['vxb1-bvi0-ip'], None, self.tb_params['VR8-G2']]],
                           [[self.tb_params['vxb1-bvi1-ip'], None, self.tb_params['VR9-G2']]]]
        self.step.genInfo(interfaces_keep)
        postDeploymentByRestURL("bridge", interfaces_keep, 64, self.sps[0])
        self.spsessions[0] = ApplianceSession(self.sps[0])

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute("subnet %s/64 nexthop %s" % (self.tg_sub, self.nexthop))  # LAN side route
        self.spsessions[1].execute("subnet %s/64 nexthop %s" % (self.wan_subnet, self.tb_params['VR3_G2']))  # WAN side route