import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_dscp_marking,
    pytest.mark.test_tc29_dscpmarking_override_passthrough_shaped_sub_int
]
class TestDSCPMarkingOverridePassthroughShapedSubInt(SystemDSCPPerfInterfaceTemp, TestCase):
    """
    VXOA-60012: Testcase to Verify per interface DSCP marking for sub interface passthrough shaped traffic.
    author: rbaranwal
    """

    def init(self):
        self.existing_dscp = 'af11'
        self.existing_tosVal = '28'
        self.new_dscp = 'cs6'
        self.wan_int = 'wan0.100'

    def test_tc29_dscpmarking_override_passthrough_shaped_sub_int(self):
        self.configurePassthroughShaped()
        time.sleep(60)


        # self.configureVlanOnWanem(self.wanemsession, self.vlan_100, self.wanem_vlan_ip, [self.sp1_vlan_ip])
        # self.add_sub_interface(self.sp1, self.dep_interfaces[0], self.sp1_vlan_ip, vlan=self.vlan_100,
        #                        wanNexthop=self.wanem_vlan_ip)

        self.update_deployment_profile(sp=self.sp1, label_update=True, interfaces=['wan0'], labels=['NoLabel'])
        time.sleep(30)

        self.configureVlanOnWanem(self.wanemsession, self.vlan_100, 'eth1', self.wanem_vlan_ip1, [self.sp1_vlan_ip])
        self.add_sub_interface(self.sp1, self.dep_interfaces[0], self.sp1_vlan_ip,
                               vlan=self.vlan_100, wanNexthop=self.wanem_vlan_ip1)

        self.AddLanRoutesOnWanem(self.wanemsession, [self.tg_client['datapath_ip']], [self.sp1_vlan_ip])

        self.AddDSCPOverride(self.wan_int, self.existing_dscp, self.new_dscp, sp=self.sp1)
        for ecn_bit, existing_tosVal in [('0','28'),('1','29'),('2','2A'),('3','2B')]:
            capdata = self.PingandCaptureJson(pingwith_tos=existing_tosVal, target_ip=self.wanem_vlan_ip1,
                                              capture_src=self.tg_client['datapath_ip'],
                                              capture_dst=self.wanem_vlan_ip1, filter_icmp_len=916)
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
                 'value': 'Passthrough_wan0.100'
                 }
            ]
            assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.wanem_vlan_ip1,
                                              sp=self.sp1, port=0,
                                              multiple_details=True, expected_flow_details=expected_flow_details))
            self.stophping3(self.tg_client)


        logging.info("Test Completed")

    def tearDown(self):
        self.stophping3(self.tg_client)
        self.step.genStep("Delete the created route policy")
        self.allspsessions[0].execute("no route-map map1 10")
        self.allspsessions[1].execute("no route-map map1 10")
        self.RemoveLanRoutesOnWanem(self.wanemsession, [self.tg_client['datapath_ip']], [self.sp1_vlan_ip])
        self.del_sub_interface(self.sp1, self.dep_interfaces[0], self.sp1_vlan_ip, vlan=self.vlan_100)
        self.removeVlanOnWanem(self.wanemsession, self.vlan_100, 'eth1', self.wanem_vlan_ip1, self.sp1_vlan_ip)
        self.update_deployment_profile(sp=self.sp1, label_update=True, interfaces=['wan0'], labels=['MPLS1'])
        closeWanemCliSession(self.wanemsession)










