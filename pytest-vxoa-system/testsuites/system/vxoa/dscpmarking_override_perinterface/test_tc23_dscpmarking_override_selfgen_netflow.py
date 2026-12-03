import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_dscp_marking,
    pytest.mark.test_tc23_dscpmarking_override_selfgen_netflow
]
class TestDSCPMarkingSelfGenNetflow(SystemDSCPPerfInterfaceTemp, TestCase):
    """
    VXOA-60007: Testcase to Verify per interface DSCP marking for self gen traffic (netflow).
    author: rbaranwal
    """

    def init(self):
        self.existing_dscp = 'any'
        self.new_dscp = 'cs6'

    def test_tc23_dscpmarking_override_selfgen_netflow(self):
        BIOdetail = {
            'name': "Catchall",
            'wanPorts': {
                "primary": ['1'],
                "backup": ['7']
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
        self.updateMGMTServices(sp=self.sp1, netflowd=self.wan_int)
        self.configureNetflowCollector(self.sp1, self.tg_server['datapath_ip'])
        time.sleep(10)
        self.starthping3(tg_client=self.tg_client, tg_server=self.tg_server)
        time.sleep(120)

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'QoS',
             'flow_field': 'Per Interface DSCP',
             'value': 'Yes'
             },
            {'section': 'General',
             'sub_section': 'QoS',
             'flow_field': 'Egress DSCP Values',
             'value': 'Multiple'
             },

        ]
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sp1, port=2055,
                                          multiple_details=True, expected_flow_details=expected_flow_details))
        expected_flow_details = [{
            'section': 'General',
            'sub_section': 'QoS',
            'flow_field': 'WAN RX DSCP',
            'value': self.new_dscp + " (ecn:0)"
        }]
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sp2, port=2055, multiple_details=True,
                                          expected_flow_details=expected_flow_details))
        self.removeNetflowCollector(self.sp1)

    def tearDown(self):
        self.removeNetflowCollector(self.sp1)
        self.updateMGMTServices(sp=self.sp1, netflowd='any')
        self.stophping3(self.tg_client)
        self.deleteDSCPOverride()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()


