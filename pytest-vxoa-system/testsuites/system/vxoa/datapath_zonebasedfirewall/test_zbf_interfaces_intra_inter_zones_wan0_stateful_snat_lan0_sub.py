import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_interfaces_intra_inter_zones_wan0_stateful_snat_lan0_sub
]
class TestZbfInterfacesIntraInterZonesWan0StatefulSnatLan0Sub(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44790: Test interfaces intra and inter zones by zoning wan0 Stateful Snat and lan0 sub together
    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG3', 'TG4']
        self.sub_spip = re.findall(r'.*\.', self.tb_params["evcb-lan0-ip"])[0] + str(
            int(re.findall(r'\d+$', self.tb_params["evcb-lan0-ip"])[0]) + 1)
        self.ports += list(self.drive_data['ports_for_allow_all'])
        self.intf_zone = {'lan0': self.zone_ids[0],
                          'lan0:1': self.zone_ids[0],
                          'lan1': self.zone_ids[2],
                          'wan0': self.zone_ids[0]}
        self.wan_fw = {'wan0': 3}
        self.flow_count = 0
        self.wesessions.append(createWanemCliSession(0))
        # security - priority, map, action, reason, ingress zone, egress zone
        self.security_group = [[None, None, None, None, None, None],
                               [None, None, None, None, None, None],
                               [None, None, None, None, None, None]]
        # route - wan routing, lan routing
        self.route_group = [[None, None],
                            [None, None],
                            [None, None]]

    def createInterfaces(self):
        # src tg session, dst tg session
        self.session_group = [[self.wesessions[0], self.tgs[0]['tgsess']],
                              [self.wesessions[0], self.tgs[1]['tgsess']],
                              [self.wesessions[0], self.tgs[1]['tgsess']]]
        # src tg dpip, dst tg dpip
        self.dpip_group = [[self.tb_params['wanem1-eth2'], self.tgs[0]['datapath_ip']],
                           [self.tb_params['wanem1-eth2'], self.tgs[1]['datapath_ip']],
                           [self.tb_params['wanem1-eth2'], self.tgs[1]['datapath_ip']]]

        self.step.genStep("Add vlan lan0:1.")
        self.spb_session.execute("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 0" % self.sub_spip)
        self.step.genStep("On tg, replace default route with nexthop %s." % self.sub_spip)
        self.delRoute(self.tgs[0]['tgsess'], 'default')
        self.addRoute(self.tgs[0]['tgsess'], 'default', self.sub_spip)

    def restore(self):
        self.step.genStep("Restore interfaces.")
        self.setInterfaceZone(restore=True)

        self.step.genStep("On tg, restore default route with nexthop %s." % self.tb_params["evcb-lan0-ip"])
        self.delRoute(self.tgs[0]['tgsess'], 'default')
        self.addRoute(self.tgs[0]['tgsess'], 'default', self.tb_params["evcb-lan0-ip"])

    def test_zbf_interfaces_intra_inter_zones_wan0_stateful_snat_lan0_sub(self):
        self.systemVxoaZoneBasedFirewallInterfacesTemp()