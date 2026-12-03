import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ospf_vrf_temp import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_bfd_bgp_ospf_neighbor_scale,
    pytest.mark.test_17_bfd_ospf_65_peers_default_segment
]
class Test17BfdOspf65PeersDefaultSegment(SystemVxoaBfdBgpOspfNeighborScaleTemp, TestCase):
    """
    Total of 65 Peers with BFD; 65 OSPF peers on Default segment; 10 routes per peer;
    use default OUTBOUND route-map for OSPF.
    Only 64 OSPF peers should come-up with 'Full' state as the maximum supported OSPF neighbors are 64.

    Test steps:
        1. Initialize Spirent and reserve the ports.
        2. Configure OSPF with BFD on Spirent - Configure 65 devices with OSPF, 10 routes per device.
        3. Configure OSPF with BFD on ECVB on below sub-interfaces and segments.
           lan0.10 - Default segment - 65 neighbors
        4. Verify only 64 OSPF peers come-up with 'Full' state as the maximum supported OSPF neighbors are 64.
        5. Verify OSPF routes on ECVB on all the configured segments.
        6. Verify OSPF routes re-distribution from ECVB to ECVA1 via SD-WAN fabric on all the configured segments.
        7. Verify OSPF interface state is 'Designated Router'
        8. Verify appliance raises alarm as we configured more than 64 OSPF neighbors.

    author: lab_user
    Category/group: Routing
    Feature: BGP, OSPF neighbor scale with BFD
    Supported version: <redacted-ip> and above
    """

    def init(self):
        self.spirent_ospf_conf_prep_data = [{'vlan_id': self.ecvb_lan0_vlan_ids[0], 'no_of_ospf_devices': 65, 'no_of_routes_per_device': self.rts_per_device}]
        self.sp_ospf_conf_data = [{'segment': self.default_segment,
                                   'sp': self.sp_b,
                                   'rtr_id': self.default_segment_rtr_id,
                                   'area': self.ospf_area,
                                   'interface': self.ecvb_lan_intfs[0] + '.' + str(self.ecvb_lan0_vlan_ids[0]),
                                   'neighbors_cnt': 65,
                                   'no_of_neighbors_on_vlan_id': {self.ecvb_lan0_vlan_ids[0]: 65}}
                                  ]

    def after(self):
        ospf_intf = self.ecvb_lan_intfs[0] + '.' + str(self.ecvb_lan0_vlan_ids[0])
        self.step.genStep('Verify OSPF interface %s state' % ospf_intf)
        op = self.sp_b_session.execute('sh ospf interface %s' % ospf_intf)
        act_ospf_intf_state = re.findall(r'Interface State (\s*\S*) (\w*\s\w*)', op, re.DOTALL)[0][1]
        exp_ospf_intf_state = self.drive_data['ospf_intf_state'][0]
        self.step.genInfo('Expected OSPF interface "%s" state is %s, actual state is %s' % (ospf_intf, exp_ospf_intf_state, act_ospf_intf_state))
        assert_equal(exp_ospf_intf_state, act_ospf_intf_state)

        exp_alarm = self.drive_data['ospf_max_nbr_alarm'][0]
        self.step.genStep('Verify alarm "%s" present' % exp_alarm)
        curr_alarms = applianceGetBySp(RestURL.ALARM, self.sp_b)
        is_ospf_max_nbr_alarm_present = False
        for alarm in curr_alarms['outstanding']:
            if alarm['description'] == exp_alarm:
                is_ospf_max_nbr_alarm_present = True
                break
        assert_true(is_ospf_max_nbr_alarm_present, "Alarm not raised even if we configure more than 64 OSPF neighbors.")

    def test_17_bfd_ospf_65_peers_default_segment(self):
        self.systemVxoaBfdBgpOspfNeighborScaleTemp()
