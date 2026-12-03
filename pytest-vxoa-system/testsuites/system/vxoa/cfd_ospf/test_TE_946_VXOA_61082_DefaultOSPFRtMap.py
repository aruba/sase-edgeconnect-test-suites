import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ospf_cfd,
    pytest.mark.test_TE_946_VXOA_61082_DefaultOSPFRtMap
]
class TestTE946VXOA61082DefaultOSPFRtMap(SystemVxoaOspfVrf, TestCase):
    """
    VXOA-62908: To verify adding and removing rules for OSPF default rtmap with different priority
                    and verifying learned rules accordingly.
    author: rbaranwal
    Category/group: Routing
    Feature: OSPF
    CFD: TE-946 VXOA-61082: OSPF route map rule with "Deny" option is not working GMS-9.1.2.40029 VXOA-<redacted-ip>_91683
    Supported version: <redacted-ip>+
    test steps:
        1. Verify route redistribution with deny rule having high priority
        2. Verify route redistribution with deny rule having high priority is deleted after disabling ospf
        and enabling it back
        3. Verify modifying rules in route map when ospf is disabled and enabling it back
        4. Verify enabling/disabling rules in routemap and entries in rtm redist table are consistent
        5. Verify routemap rules are updated properly when BGP is not enabled on the appliance

    """
    def init(self):
        self.default_rtmap_ospf = {"default_rtmap_to_ospf": {
            "map_type": "ospf-out", "prio": {
                "65515": {"set": {"action": "permit"},
                          "match": {"src_proto": "subshare"}, "comment": "", "gms_marked": False, "enabled": True},
                "65520": {"set": {"action": "deny"},
                          "match": {"src_proto": "local"}, "comment": "", "gms_marked": False, "enabled": True},
                "65535": {"set": {"action": "deny"},
                          "match": {"src_proto": "bgp"}, "comment": "", "gms_marked": False, "enabled": True}}}}

        self.custom_rtmap_ospf = {"default_rtmap_to_ospf": {
            "map_type": "ospf-out", "prio": {
                "10": {"set": {"action": "deny"},
                       "match": {"prefix": "", "comm_flt": "", "ospf_tag": "", "src_proto": "subshare"},
                       "gms_marked": False, "enabled": True},
                "65515": {"set": {"action": "permit"},
                          "match": {"src_proto": "subshare"}, "comment": "", "gms_marked": False, "enabled": True},
                "65520": {"set": {"action": "deny"},
                          "match": {"src_proto": "local"}, "comment": "", "gms_marked": False, "enabled": True},
                "65535": {"set": {"action": "deny"},
                          "match": {"src_proto": "bgp"}, "comment": "", "gms_marked": False, "enabled": True}}}}

        self.rtr_id = (lab_credentials.get('ip_0381'))
        self.vr_names = [self.tb_vrs[1]]  # using VR2
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.ospf_on_vr = {
            '0': {
                'process_id': self.ospf_proc_id,
                'router_id': self.vr_g1_ips[1],  # VR2
                'redistribute': [['connected'],
                                 ['static']],
                'auth': [
                    [self.ospf_area, 'None', self.vr_intfs[0]]
                ],
                'network': [
                    [self.ecva_wan_nw_ids[2], self.ospf_wildcard_mask, self.ospf_area]
                ]
            }
        }
        self.ospf_learned_route = '.'.join(self.ecvb_lan_ips[0].split('.')[0:-1]) + '.0/' + '24'

    def test_TE_946_VXOA_61082_DefaultOSPFRtMap(self):
        self.step.genStep("Scenario 1: Verify route redistribution with deny rule having high priority")
        self.configOspf(self.app_a, rtr_id=self.rtr_id)
        time.sleep(60)
        assert_true(self.ospf_learned_route in self.getVrOspfRoutes(self.vrs[0]['vr_sess'], full_details=False))
        self.ConfigOSPF_rtmap(self.app_a, self.custom_rtmap_ospf)
        self.match_rtm_redist_output(self.app_a_session, self.custom_rtmap_ospf)
        time.sleep(60)
        self.step.genStep("Verfiy learned routes on VR")
        assert_false(self.ospf_learned_route in self.getVrOspfRoutes(self.vrs[0]['vr_sess'], full_details=False))

        self.step.genStep("Scenario 2: Verify route redistribution with deny rule having high priority is deleted "
                          "after disabling ospf and enabling it back")
        self.disableOspf(self.app_a, del_areas_intf=False)
        self.ConfigOSPF_rtmap(self.app_a, self.default_rtmap_ospf)
        self.configOspf(self.app_a, rtr_id=self.rtr_id)
        time.sleep(30)
        self.match_rtm_redist_output(self.app_a_session, self.default_rtmap_ospf)
        assert_true(self.getOspfNeighborsState(self.app_a, neighbors=[self.vr_g1_ips[1]]), 'Full')
        time.sleep(30)
        assert_true(self.ospf_learned_route in self.getVrOspfRoutes(self.vrs[0]['vr_sess'], full_details=False))

        self.step.genStep("Scenario 3: Verify modifying rules in route map when ospf is disabled and enabling it back")
        self.disableOspf(self.app_a, del_areas_intf=False)
        self.ConfigOSPF_rtmap(self.app_a, self.custom_rtmap_ospf)
        self.configOspf(self.app_a, rtr_id=self.rtr_id)
        time.sleep(30)
        self.match_rtm_redist_output(self.app_a_session, self.custom_rtmap_ospf)
        assert_true(self.getOspfNeighborsState(self.app_a, neighbors=[self.vr_g1_ips[1]]), 'Full')
        time.sleep(30)
        assert_false(self.ospf_learned_route in self.getVrOspfRoutes(self.vrs[0]['vr_sess'], full_details=False))

        self.step.genStep("Scenario 10: Verify routemap rules are updated properly "
                          "when BGP is not enabled on the appliance")
        self.disableBgp(self.app_a)
        self.disableOspf(self.app_a, del_areas_intf=False)
        self.ConfigOSPF_rtmap(self.app_a, self.custom_rtmap_ospf)
        self.configOspf(self.app_a, rtr_id=self.rtr_id, redist_map='default_rtmap_to_ospf')
        time.sleep(30)
        self.match_rtm_redist_output(self.app_a_session, self.custom_rtmap_ospf)
        assert_false(self.ospf_learned_route in self.getVrOspfRoutes(self.vrs[0]['vr_sess'], full_details=False))

    def tearDown(self):
        self.ConfigOSPF_rtmap(self.app_a, self.default_rtmap_ospf)
