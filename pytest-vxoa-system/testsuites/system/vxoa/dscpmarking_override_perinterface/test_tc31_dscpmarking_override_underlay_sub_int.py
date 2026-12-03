import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_dscp_marking,
    pytest.mark.test_tc31_dscpmarking_override_underlay_sub_int
]
class TestDSCPMarkingUnderlaySubInt(SystemDSCPPerfInterfaceTemp, TestCase):
    """
    VXOA-60013: Testcase to Verify per interface DSCP marking for for sub interface underlay tunnels.
    author: rbaranwal
    """

    def init(self):
        self.existing_dscp = 'af11'
        self.new_dscp = 'cs6'
        self.existing_tosVal = '28'
        self.wan_int = 'wan0.100'
        self.update_dep_wan0_100 = [
            {
                "zone": 0,
                "label": 'MPLS1',
                "ip": self.sp1_vlan_ip,  # ECVA wan0.100 sub ifcae ip - <redacted-ip>
                "vlan": self.vlan_100
            }]
        self.update_dep_wan0_200 = [
            {
                "zone": 0,
                "label": 'MPLS1',
                "ip": self.sp2_vlan_ip,  # ECVA wan0.100 sub ifcae ip - <redacted-ip>
                "vlan": self.vlan_200
            }]

    def test_tc31_dscpmarking_override_underlay_sub_int(self):
        self.update_deployment_profile(sp=self.sp1, label_update=True, interfaces=['wan0'], labels=['NoLabel'])
        self.update_deployment_profile(sp=self.sp2, label_update=True, interfaces=['wan0'], labels=['NoLabel'])

        self.configureVlanOnWanem(self.wanemsession, self.vlan_100, 'eth1', self.wanem_vlan_ip1, [self.sp1_vlan_ip])
        self.add_sub_interface(self.sp1, self.dep_interfaces[0], self.sp1_vlan_ip,
                               vlan=self.vlan_100, wanNexthop=self.wanem_vlan_ip1, update_dep=self.update_dep_wan0_100[0])
        self.configureVlanOnWanem(self.wanemsession, self.vlan_200, 'eth2', self.wanem_vlan_ip2, [self.sp2_vlan_ip])
        self.add_sub_interface(self.sp2, self.dep_interfaces[0], self.sp2_vlan_ip,
                               vlan=self.vlan_200, wanNexthop=self.wanem_vlan_ip2, update_dep=self.update_dep_wan0_200[0])


        BIOdetail = {
            'name': "Catchall",
            'wanPorts': {
                "primary": ['1'],
                "backup": []
            },
            'boostTraffic': True,
            'wanDscp': 'trust-lan',
            'zoneId': 0,
            'overlayFallbackOption': '1',
            'internetPolicy': {
                'policyList': ['backhaul_via_overlay', 'local_breakout'],
                'localBreakout': {'primary': ['2'], "backup": []}},
            'match': {
                'overlayAcl': "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"
            }
        }
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO="Catchall", sps=[self.sp1, self.sp2])
        self.verifyTunnelsUpCount(self.allspsessions, max_tun=2, loops=60, passthroughinclude=False)

        self.AddDSCPOverride(self.wan_int, self.existing_dscp, self.new_dscp, sp=self.sp1)
        capdata = self.PingandCaptureJson(pingwith_tos=self.existing_tosVal, filter_udp_len=1004,
                                          capture_src=self.sp1_vlan_ip, capture_dst=self.sp2_vlan_ip)
        exp_dscp_val = self.dscp_map[self.new_dscp]['decimal']
        self.verifyCaptureDSCPvalues(capdata, exp_dscp_val)

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'QoS',
             'flow_field': 'Per Interface DSCP',
             'value': 'Yes'
             }
            ,
            {'section': 'General',
             'sub_section': 'QoS',
             'flow_field': 'Egress DSCP Values',
             'value': 'Multiple'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': self.ol_tunnel
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'], sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details))
        expected_flow_details = [{
            'section': 'General',
            'sub_section': 'QoS',
            'flow_field': 'WAN RX DSCP',
            'value': self.new_dscp + " (ecn:0)"
        }]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sp2, port=0, multiple_details=True, expected_flow_details=expected_flow_details))
        self.stophping3(self.tg_client)


        logging.info("Test Completed")

    def tearDown(self):
        self.stophping3(self.tg_client)
        self.cleanupFiles()
        self.del_sub_interface(self.sp1, self.dep_interfaces[0], self.sp1_vlan_ip, vlan=self.vlan_100)
        self.del_sub_interface(self.sp2, self.dep_interfaces[0], self.sp2_vlan_ip, vlan=self.vlan_200)
        self.removeVlanOnWanem(self.wanemsession, self.vlan_100, 'eth1', self.wanem_vlan_ip1, self.sp1_vlan_ip)
        self.update_deployment_profile(self.sp1)
        self.removeVlanOnWanem(self.wanemsession, self.vlan_200, 'eth2', self.wanem_vlan_ip2, self.sp2_vlan_ip)
        self.update_deployment_profile(self.sp2)
        closeWanemCliSession(self.wanemsession)
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()









