import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_dscp_marking,
    pytest.mark.test_tc33_dscpmarking_override_modify_label
]
class TestDSCPMarkingOverrideModifyLabel(SystemDSCPPerfInterfaceTemp, TestCase):
    """
    VXOA-60015: Testcase to Verify per interface DSCP marking for labels by chaning the label on the interface. Rule if any for the changed label should take effect.
    author: rbaranwal
    """

    def init(self):
        self.newlabelname = 'customlabel'
        self.newlabelid = "11"
        self.wan_label1 = 'MPLS1'
        self.existing_dscp = 'af11'
        self.existing_tosVal = '28'
        self.new_dscp1 = 'cs6'
        self.wan_label2 = self.newlabelname
        self.new_dscp2 = 'cs2'

        #self.tgs = createAllTgInfos()
        #self.tg_client = self.tgs[0]  # Traffic Generator A
        #self.tg_server = self.tgs[1]  # Traffic Generator B


    def test_tc33_dscpmarking_override_modify_label(self):
        self.step.genStep("Delete all unuseful route policies")
        deleteRoutePolicies(self.allspsessions[0])
        deleteRoutePolicies(self.allspsessions[1])
        self.step.genStep("Add a new higher priority route policy Set Action to Pass-through-Unshaped")
        self.allspsessions[0].execute("route-map map1 10 match protocol ip any any")
        self.allspsessions[0].execute("route-map map1 10 set pass-through shaped")
        self.allspsessions[1].execute("route-map map1 10 match protocol ip any any")
        self.allspsessions[1].execute("route-map map1 10 set pass-through shaped")
        time.sleep(60)
        self.AddMultipleDSCPOverride([self.wan_label1, self.wan_label2], [self.existing_dscp, self.existing_dscp], [self.new_dscp1, self.new_dscp2], [10, 20])
        time.sleep(3)
        capdata = self.PingandCaptureJson(pingwith_tos=self.existing_tosVal,
                                          capture_src=self.tg_client['datapath_ip'], capture_dst=self.tg_server['datapath_ip'], filter_icmp_len=916)
        exp_dscp_val = self.dscp_map[self.new_dscp1]['decimal']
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
            'value': self.new_dscp1 + " (ecn:0)"
        }]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sp2, port=0, multiple_details=True, expected_flow_details=expected_flow_details))
        self.stophping3(self.tg_client)

        self.add_interfacelabel()
        assert (self.verifyLabelfromAppliance(self.sp1, interface_type='wan', label_name=self.newlabelname))
        self.step.genStep("Labels synced successfully to Appliance")
        self.update_deployment_profile(sp=self.sp1, label_update=True, interfaces=[self.wan_int], labels=[self.newlabelname])
        time.sleep(60)
        capdata = self.PingandCaptureJson(pingwith_tos=self.existing_tosVal,
                                          capture_src=self.tg_client['datapath_ip'],
                                          capture_dst=self.tg_server['datapath_ip'], filter_icmp_len=916)
        exp_dscp_val = self.dscp_map[self.new_dscp2]['decimal']
        self.verifyCaptureDSCPvalues(capdata, exp_dscp_val)

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': "Passthrough_%s_%s" % (self.newlabelname, self.wan_int)
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details))
        expected_flow_details = [{
            'section': 'General',
            'sub_section': 'QoS',
            'flow_field': 'WAN RX DSCP',
            'value': self.new_dscp2 + " (ecn:0)"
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
        self.update_deployment_profile(sp=self.sp1, label_update=True, interfaces=[self.wan_int],
                                       labels=[self.all_wan_labels[0]])



