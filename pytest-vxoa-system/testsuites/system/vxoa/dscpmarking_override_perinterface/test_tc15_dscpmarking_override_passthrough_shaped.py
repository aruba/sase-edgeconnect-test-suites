import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_dscp_marking,
    pytest.mark.test_tc15_dscpmarking_override_passthrough_shaped
]
class TestDSCPMarkingOverridePassthroughShaped(SystemDSCPPerfInterfaceTemp, TestCase):
    """
    VXOA-59999: Testcase to Verify per interface DSCP marking for Passthrough shaped traffic.
    author: rbaranwal
    """

    def init(self):
        self.existing_dscp = 'af11'
        self.existing_tosVal = '28'
        self.new_dscp = 'cs6'

    def test_tc15_dscpmarking_override_passthrough_shaped(self):
        self.enableSubnetSharing(self.sps)
        self.configurePassthroughShaped()
        time.sleep(60)
        self.AddDSCPOverride(self.wan_int, self.existing_dscp, self.new_dscp, sp=self.sp1)
        for ecn_bit, existing_tosVal in [('0','28'),('1','29'),('2','2A'),('3','2B')]:
            capdata = self.PingandCaptureJson(pingwith_tos=existing_tosVal,
                                              capture_src=self.tg_client['datapath_ip'],
                                              capture_dst=self.tg_server['datapath_ip'], filter_icmp_len=916)
            exp_dscp_val = self.dscp_map[self.new_dscp]['decimal']
            self.verifyCaptureDSCPvalues(capdata, exp_dscp_val, ecn_bit)

            expected_flow_details = [
                {'section': 'General',
                 'sub_section': 'QoS',
                 'flow_field': 'Per Interface DSCP',
                 'value': 'Yes'
                 },
                {'section': 'General',
                 'sub_section': 'Route',
                 'flow_field': 'Tx Action',
                 'value': 'Passthrough_MPLS1_wan0'
                 }
            ]
            assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                              sp=self.sp1, port=0,
                                              multiple_details=True, expected_flow_details=expected_flow_details))
            expected_flow_details = [{
                'section': 'General',
                'sub_section': 'QoS',
                'flow_field': 'WAN RX DSCP',
                'value': self.new_dscp + " (ecn:%s)" % ecn_bit
            }]
            assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                              sp=self.sp2, port=0, multiple_details=True,
                                              expected_flow_details=expected_flow_details))
            self.stophping3(self.tg_client)


        logging.info("Test Completed")

    def tearDown(self):
        self.stophping3(self.tg_client)
        self.step.genStep("Delete the created route policy")
        self.allspsessions[0].execute("no route-map map1 10")
        self.allspsessions[1].execute("no route-map map1 10")









