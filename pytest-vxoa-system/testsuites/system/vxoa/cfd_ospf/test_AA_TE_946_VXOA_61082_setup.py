import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ospf_cfd,
    pytest.mark.test_AA_TE_946_VXOA_61082_setup
]
class TestAATE946VXOA61082Setup(SystemVxoaOspfVrf, TestCase):
    """
    VXOA-62907: setup file for OSPF rtmap verification testcases.
    author: rbaranwal
    Category/group: Routing
    Feature: OSPF
    CFD: TE-946 VXOA-61082: OSPF route map rule with "Deny" option is not working GMS-9.1.2.40029 VXOA-<redacted-ip>_91683
    Supported version: <redacted-ip>+
    test steps:
        1. Create and Apply BIO to both the appliances
        2. Enable subnet sharing on both the appliance
        3. Configure OSPF on VR
        4. Apply OSPF config on appliance
    """
    def init(self):
        self.rtr_id = (lab_credentials.get('ip_0381'))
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
        self.default_rtmap_ospf = {"default_rtmap_to_ospf": {
            "map_type": "ospf-out", "prio": {
                "65515": {"set": {"action": "permit"},
                          "match": {"src_proto": "subshare"}, "comment": "", "gms_marked": False, "enabled": True},
                "65520": {"set": {"action": "deny"},
                          "match": {"src_proto": "local"}, "comment": "", "gms_marked": False, "enabled": True},
                "65535": {"set": {"action": "deny"},
                          "match": {"src_proto": "bgp"}, "comment": "", "gms_marked": False, "enabled": True}}}}

        self.BIO = self.drive_data["BIO"][0]
        self.vr_names = [self.tb_vrs[1]]  # using VR2
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.step.genStep("Clear OSPF configuration on Appliance")
        self.disableOspf(self.app_a)
        self.step.genStep("Clear OSPF configuration on VR")
        self.removeOspfOnVRs()
        self.ospf_learned_route = '.'.join(self.ecvb_lan_ips[0].split('.')[0:-1]) + '.0/' + '24'

    def test_AA_TE_946_VXOA_61082_setup(self):
        labels_data = {"wan": {"1": {"name": "MPLS1", "active": True, "topology": 0},
                               "2": {"name": "INET1", "active": True, "topology": 0},
                               "3": {"name": "LTE", "active": True, "topology": 2},
                               "6": {"name": "INET2", "active": True, "topology": 0},
                               "7": {"name": "MPLS2", "active": True, "topology": 0}},
                       "lan": {"4": {"name": "Voice", "active": True, "topology": 0},
                               "5": {"name": "Data", "active": True, "topology": 0}}}
        self.removeBIO()
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, labels_data)
        time.sleep(60)
        self.update_deployment_profile(self.app_a, interfaces=self.drive_data['ecva_interfaces'],
                                       labels=self.drive_data['ecva_labels'])
        self.update_deployment_profile(self.app_b, interfaces=self.drive_data['ecvb_interfaces'],
                                       labels=self.drive_data['ecvb_labels'])
        self.enableSubnetSharing()
        self.createBIO()
        self.applyBIO()
        time.sleep(60)
        self.step.genStep("Configure ospf on VR")
        self.configOspfOnVR()
        self.step.genStep("Configure ospf on appliance:SP1")
        self.ConfigOSPF_rtmap(self.app_a, self.default_rtmap_ospf)
        self.configOspf(self.app_a, rtr_id=self.rtr_id)
        self.addArea(self.app_a)
        self.addOspfInterface(self.app_a, self.ecva_intfs[2])  # wan2
        time.sleep(30)
        assert_true(self.getOspfNeighborsState(self.app_a, neighbors=[self.vr_g1_ips[1]]), 'Full')

    def tearDown(self):
        pass
