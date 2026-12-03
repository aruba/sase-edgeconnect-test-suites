import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_dscp_marking,
    pytest.mark.test_tc20_dscpmarking_override_remove_label
]
class TestDSCPMarkingOverrideRemoveLabel(SystemDSCPPerfInterfaceTemp, TestCase):
    """
    VXOA-60004: Testcase to Verify deleting the label makes the DSCP marking override rule invalid and the packets are not marked with the rule.
    author: rbaranwal
    """

    def init(self):
        self.existing_dscp = 'af11'
        self.existing_tosVal = '28'
        self.new_dscp = 'cs6'

    def test_tc20_dscpmarking_override_remove_label(self):
        self.update_deployment_profile(self.sp1)
        self.configurePassthroughShaped()
        time.sleep(60)
        self.AddDSCPOverride('MPLS1', self.existing_dscp, self.new_dscp, sp=self.sp1)
        capdata = self.PingandCaptureJson(pingwith_tos=self.existing_tosVal,
                                          capture_src=self.tg_client['datapath_ip'],
                                          capture_dst=self.tg_server['datapath_ip'],
                                          filter_icmp_len=916)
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
             'value': 'Passthrough_MPLS1_wan0'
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

        # Remove label on wan interface
        #self.allspsessions[0].execute("no interface %s label" % self.wan_int)
        #self.remove_label(self.wan_int, sp=self.sp1)
        self.update_deployment_profile(sp=self.sp1, label_update=True, interfaces=[self.wan_int],
                                       labels=['NoLabel'])
        time.sleep(60)
        capdata = self.PingandCaptureJson(pingwith_tos=self.existing_tosVal,
                                          capture_src=self.tg_client['datapath_ip'],
                                          capture_dst=self.tg_server['datapath_ip'],
                                          filter_icmp_len=916)
        exp_dscp_val = self.dscp_map[self.existing_dscp]['decimal']
        self.verifyCaptureDSCPvalues(capdata, exp_dscp_val)

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'Passthrough_wan0'
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details))
        expected_flow_details = [{
            'section': 'General',
            'sub_section': 'QoS',
            'flow_field': 'WAN RX DSCP',
            'value': self.existing_dscp + " (ecn:0)"
        }]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sp2, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))

        logging.info("Test Completed")

    def tearDown(self):
        self.stophping3(self.tg_client)
        self.step.genStep("Delete the created route policy")
        self.allspsessions[0].execute("no route-map map1 10")
        self.allspsessions[1].execute("no route-map map1 10")
        self.update_deployment_profile(self.sp1)



