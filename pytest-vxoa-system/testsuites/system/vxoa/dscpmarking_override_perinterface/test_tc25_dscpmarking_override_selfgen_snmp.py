import pytest
import lab_credentials
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_dscp_marking,
    pytest.mark.test_tc25_dscpmarking_override_selfgen_snmp
]
class TestDSCPMarkingSelfGenSNMP(SystemDSCPPerfInterfaceTemp, TestCase):
    """
    VXOA-60009: Testcase to Verify per interface DSCP marking for self gen traffic (snmp).
    author: rbaranwal
    """

    def init(self):
        self.existing_dscp = 'any'
        self.new_dscp = 'cs6'
        self.snmpv3user = 'admin123'
        self.snmpv3password = lab_credentials.get('snmp_password')

    def test_tc25_dscpmarking_override_selfgen_snmp(self):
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
        self.enablesnmpv1v2v3(self.sp1)

        self.AddDSCPOverride(self.wan_int, self.existing_dscp, self.new_dscp, sp=self.sp1)
        self.updateMGMTServices(sp=self.sp1, snmpd=self.wan_int)
        self.snmp_v1_get(self.tg_server, self.src_ip)
        exp_dscp_val = self.dscp_map[self.new_dscp]['decimal']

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
        assert_true(self.verifyFlowDetail(src_ip=self.tg_server['datapath_ip'], dst_ip=self.src_ip,
                                          sp=self.sp1, port=161,
                                          multiple_details=True, expected_flow_details=expected_flow_details))
        expected_flow_details = [{
            'section': 'General',
            'sub_section': 'QoS',
            'flow_field': 'WAN RX DSCP',
            'value': self.new_dscp + " (ecn:0)"
        }]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_server['datapath_ip'], dst_ip=self.src_ip,
                                          sp=self.sp2, port=161, multiple_details=True,
                                          expected_flow_details=expected_flow_details))

    def tearDown(self):
        self.disablesnmpv1v2v3(self.sp1)
        self.updateMGMTServices(sp=self.sp1, snmpd='any')
        self.deleteDSCPOverride()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

