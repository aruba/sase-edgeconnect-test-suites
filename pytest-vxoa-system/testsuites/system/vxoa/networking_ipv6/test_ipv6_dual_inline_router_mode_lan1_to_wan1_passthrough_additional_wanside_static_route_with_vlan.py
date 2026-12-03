import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6
]
class TestIPV6DualInlineLan1toWan1PassthroughAdditionalWanSideStaticRouteWithVlan(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-39176: Dual Inline Router Mode - LAN1 to WAN1 - Pass-Through, Additional Wan Side Static route with VLAN - IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxc1', 'vxb1']
        self.tgs_name = ['tgc5', 'tgb5']
        self.vrs_name = ['VR27', 'VR18']
        self.wan_nh_2 = self.tb_params['VR15-G2-VLAN-IP']
        self.wan_nh_1 = self.tb_params['VR27-G2-VLAN-IP']
        self.lan_nh = self.tb_params['VR18-G1-VLAN-IP']
        self.wan_ips = [self.tb_params['vxc1-wan1-vlan-ip']]
        self.def_tunnel = 'nexthop_%s_wan1.%s' % (self.wan_nh_1, self.tb_params['vxc1-wan1-vlan-id-add'])
        self.cus_tunnel = genRandomChar('alphabet', 8)
        self.def_wan_routing = '%s (%s)' % (self.pass_through, self.def_tunnel)
        self.cus_wan_routing = '%s (%s)' % (self.cus_tunnel, self.def_tunnel)
        self.def_lan_routing = 'nexthop_%s_lan1.%s' % (self.lan_nh, self.tb_params['vxc1-lan1-vlan-id'])
        self.lan_sub = re.findall(r'.*::', self.tb_params['tgc5-eth1'])[0]
        self.wan_sub = re.findall(r'.*::', self.tb_params['tgb5-eth1'])[0]
        self.lan_next = re.findall(r'.*::', self.tb_params['vxc1-lan1-ip'])[0]

    def test_ipv6_dual_inline_router_mode_lan1_to_wan1_passthrough_additional_wanside_static_route_with_vlan(self):
        self.systemVxoaIPv6PassthroughTemp()

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute(
            "subnet %s/64 nexthop %s dir from-wan" % (self.lan_sub, self.lan_nh))  # LAN side route
        # next-hop wan_nh_1, metric 1;next-hop wan_nh_2, metric 2;
        self.spsessions[0].execute(
            "subnet %s/64 nexthop %s metric 1 " % (self.wan_sub, self.wan_nh_1))  # WAN side route 1
        self.spsessions[0].execute(
            "subnet %s/64 nexthop %s dir from-lan" % (self.wan_sub, self.wan_nh_1))  # WAN side route 1
        self.spsessions[0].execute(
            "subnet %s/64 nexthop %s metric 2" % (self.wan_sub, self.wan_nh_2))  # WAN side route 2
        self.spsessions[0].execute(
            "subnet %s/64 nexthop %s dir from-lan" % (self.wan_sub, self.wan_nh_2))  # WAN side route 2
        time.sleep(15)

    def before(self):
        self.step.genStep("Configure %s default router." % self.vrs_name[0])
        self.confVrRoute(self.vrs[0]['vr_sess'], self.lan_sub + "/64", self.tb_params['vxc1-wan1-vlan-ip'],
                         self.tb_params['vxc1-wan1-ip'])
        self.confVrRoute(self.vrs[0]['vr_sess'], self.lan_next + "/64", self.tb_params['vxc1-wan1-vlan-ip'],
                         self.tb_params['vxc1-wan1-ip'])
        self.step.genStep("Configure %s default router." % self.vrs_name[1])
        self.confVrRoute(self.vrs[1]['vr_sess'], '::/0', self.tb_params['vxc1-lan1-vlan-ip'],
                         self.tb_params['vxc1-lan1-ip'])

    def changeDeployment(self):
        self.step.genStep("Add VLAN interfaces lan1.x and wan1.x.")
        self.spsessions[0].execute('system router rtr2 ip %s /64 nexthop %s vlan %s' %
                                   (self.tb_params['vxc1-lan1-vlan-ip'], self.lan_nh,
                                    self.tb_params['vxc1-lan1-vlan-id']))
        self.spsessions[0].execute('system router rtr4 ip %s /64 nexthop %s vlan %s' %
                                   (self.tb_params['vxc1-wan1-vlan-ip'], self.wan_nh_1,
                                    self.tb_params['vxc1-wan1-vlan-id-add']))

    def restore(self):
        self.step.genStep("Restore %s default router." % self.vrs_name[0])
        self.confVrRoute(self.vrs[0]['vr_sess'], self.lan_sub + "/64", self.tb_params['vxc1-wan1-ip'],
                         self.tb_params['vxc1-wan1-vlan-ip'])
        self.confVrRoute(self.vrs[0]['vr_sess'], self.lan_next + "/64", self.tb_params['vxc1-wan1-ip'],
                         self.tb_params['vxc1-wan1-vlan-ip'])
        self.step.genStep("Restore %s default router." % self.vrs_name[1])
        self.confVrRoute(self.vrs[1]['vr_sess'], '::/0', self.tb_params['vxc1-lan1-ip'],
                         self.tb_params['vxc1-lan1-vlan-ip'])

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = ["no system router rtr2", "no system router rtr4"] + [x for x in self.sps[0]['init_script'].splitlines() if 'rtr2' in x or 'rtr4' in x]
        for cmd in cmds: self.spsessions[0].execute(cmd)