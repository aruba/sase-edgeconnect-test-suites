import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_dscp_marking,
    pytest.mark.test_tc35_dscpmarking_override_vrf_enabled
]
class TestDSCPMarkingVRFEnabled(SystemDSCPPerfInterfaceTemp, SystemVxoaVRFTemp, TestCase):
    """
    VXOA-60017: Testcase to Verify per interface DSCP marking for appliance with segmentation enabled.
    author: rbaranwal
    """

    def init(self):
        self.existing_dscp = 'af11'
        self.new_dscp = 'cs6'
        self.ecn_tosValmap_for_af11 = [('0', '28'), ('1', '29'), ('2', '2A'), ('3', '2B')]

    def test_tc35_dscpmarking_override_vrf_enabled(self):
        self.vrf_init()
        self.add_interfacelabel()
        self.add_segments()
        self.add_zones()
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(
            self.sp1)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(
            self.sp2)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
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
        for ecn_bit, existing_tosVal in self.ecn_tosValmap_for_af11:
            capdata = self.PingandCaptureJson(pingwith_tos=existing_tosVal, filter_udp_len=1004)
            exp_dscp_val = self.dscp_map[self.new_dscp]['decimal']
            self.verifyCaptureDSCPvalues(capdata, exp_dscp_val, ecn_bit)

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
                'value': self.new_dscp + " (ecn:%s)" % ecn_bit
            }]
            assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                              sp=self.sp2, port=0, multiple_details=True, expected_flow_details=expected_flow_details))
            self.stophping3(self.tg_client)

        #
        self.tg_server = createSpecificTgInfos(['autovrf7-tgb3'], 'full')[0]
        self.addIntersegment_DNAT(src_segment=self.all_segments[0], dst_segment=self.all_segments[1],
                                  dst_ip=self.tg_server['datapath_ip'] + '/32')
        self.addSecurityPolicy_vrf(src_zone='Default', dst_zone='Default', src_segment=self.all_segments[0],
                                   dst_segment=self.all_segments[1], action="allow")
        time.sleep(90)
        capdata = self.PingandCaptureJson(pingwith_tos='28', filter_udp_len=1004)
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
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details))
        expected_flow_details = [{
            'section': 'General',
            'sub_section': 'QoS',
            'flow_field': 'WAN RX DSCP',
            'value': self.new_dscp + " (ecn:0)"
        }]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sp2, port=0, multiple_details=True, expected_flow_details=expected_flow_details))

        logging.info("Test Completed")

    def tearDown(self):
        self.stophping3(self.tg_client)
        self.cleanupFiles()
        self.delete_segments()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()









