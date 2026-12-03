import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.system_test_vrf_acl_group,
    pytest.mark.address_group,
    pytest.mark.test_tc01_config_acl_group
]
class Test01ConfigureAclGroup(SystemVrfAclGroupTemp, TestCase):
    """
    VXOA-61452: Testcase to configure address group and verify traffic
    Author: mchavda
    Category/group: acl_group, address_group
    Feature: acl group
    Supported version: 9.1.x
    Testplan/Testcase numbers: ACL_Group_2_Testplan.xlsx/1
    Test steps:
    1. Configure source address group
    2. Configure BIO, use src address group in Overlay ACL
    3. Verify ping traffic goes over overlay tunnels and source address group should be tga1 datapath ip's group name
    """

    def test_tc01_config_acl_group(self):
        self.configureAddressGroup(name=self.src_add_grp, includedIps=[self.dnat_dest_ip1])
        self.step.genInfo(self.getAddressGroup())
        time.sleep(120)

        BIOdetail = {
                        "name": self.BIO1,
                        "topology": {
                            "topologyType": 1,
                            "hubs": [],
                            "useRegions": False,
                            "externalHubs": []
                        },
                        "match": {
                            "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"100\":{\"src_addrgrp_groups\":\"src_address_group\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"
                        },
                        "brownoutThresholds": {
                            "loss": 0,
                            "latency": 0,
                            "jitter": 0
                        },
                        "wanPorts": {
                            "primary": [self.MPLS1, self.INET1],
                            "backup": [],
                            "multiCrossConnect": {},
                            "secondary": []
                        },
                        "bondingPolicy": 1,
                        "useBackupOnBrownout": False,
                        "pathLoading": 3,
                        "minFecPercentage": 2,
                        "maxFecPercentage": 20,
                        "disqualifyBehavior": 1,
                        "linkReorderFrequency": 2,
                        "minPOCWait": 0,
                        "maxPOCWait": 100,
                        "fecWaitTime": 80,
                        "wanLabelMap": {},
                        "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": False,
                        "overlayFallbackOption": "3",
                        "lanDscp": "trust-lan",
                        "wanDscp": "be",
                        "internetPolicy": {
                            "policyList": ["backhaul_via_overlay", "local_breakout"],
                            "localBreakout": {
                                "primary": [self.INET1],
                                "backup": []
                            },
                            "pathLoad": 1,
                            "serviceLevelObjective": 1,
                            "brownoutLossThreshold": 0,
                            "brownoutLatencyThreshold": 0,
                            "brownoutJitterThreshold": 0,
                            "bandwidthThreshold": 80,
                            "excludeBrownoutLinks": False
                        },
                        "zoneId": 0,
                        "useSecondaryOnBrownout": False
                    }

        self.createBIO_vrf(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.BIO1, sps=[self.sp1, self.sp2])
        self.verifyAddressGroup(self.src_add_grp)
        time.sleep(30)

        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, ping=True, tcp_ports=[], udp_ports=[])
        expected_flow_details1 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': '{} (ACL: 100)'.format(self.def_route_map_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ol_ecvb_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ol_ecvb_tunnel},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Address Group', 'value': self.src_add_grp},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Address Group', 'value': "unknown"}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0, multiple_details=True, expected_flow_details=expected_flow_details1))

        expected_flow_details2 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map',
             'value': 'Enforce Overlay ({})'.format(self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ol_ecva_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ol_ecva_tunnel},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Address Group', 'value': "unknown"},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Address Group', 'value': self.src_add_grp}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details2))
