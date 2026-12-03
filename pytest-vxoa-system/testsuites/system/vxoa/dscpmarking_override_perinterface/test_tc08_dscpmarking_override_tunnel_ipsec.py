import pytest
import logging

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_dscp_marking,
    pytest.mark.test_tc08_dscpmarking_override_tunnel_ipsec
]
class TestDSCPOverrideTunnelsIPSEC(SystemDSCPPerfInterfaceTemp, TestCase):
    """
    VXOA-59994: Testcase to Verify per interface DSCP marking for IPSec underlay tunnels.
    author: rbaranwal
    """

    def init(self):
        self.existing_dscp = 'any'
        self.new_dscp = 'cs6'

    def test_tc08_dscpmarking_override_tunnel_ipsec(self):
        tunnels = self.createTunnels(tunnel_type='ipsec')
        self.configRoutePolicy(self.sp1, tunnels[0])
        self.configRoutePolicy(self.sp2, tunnels[1])
        self.verifyTunnelsUpCount(self.allspsessions, max_tun=1, loops=60, passthroughinclude=False)
        self.AddDSCPOverride(self.wan_int, self.existing_dscp, self.new_dscp, sp=self.sp1)
        capdata = self.PingandCaptureJson()
        exp_dscp_val = self.dscp_map[self.new_dscp]['decimal']
        self.verifyCaptureDSCPvalues(capdata, exp_dscp_val)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'QoS',
             'flow_field': 'Per Interface DSCP',
             'value': 'Yes'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': self.tunnel_names[0]
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'], sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details))
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'QoS',
             'flow_field': 'WAN RX DSCP',
             'value': self.new_dscp + " (ecn:0)"
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details))
        logging.info("Test Completed")

    def tearDown(self):
        self.stophping3(self.tg_client)
        self.deleteDSCPOverride()
        self.cleanupFiles()
        self.deleteTunnel(self.allspsessions)
        self.step.genStep("Delete the created route policy")
        for sess in self.allspsessions:
            deleteRoutePolicies(sess)