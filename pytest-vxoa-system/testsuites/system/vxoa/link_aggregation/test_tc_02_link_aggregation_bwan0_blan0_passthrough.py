import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_link_aggregation,
    pytest.mark.test_tc_02_link_aggregation_bwan0_blan0_passthrough
]
class TestLinkAggregationbwan0blan0Passthrough(SystemLinkAggregationTemp, TestCase):
    """
    VXOA-60323: "Testcase to create Link Aggregation Group bwan0 with wan0 and wan1. Apply bwan0 as a WAN-if interface with IP address on Deployment page.
                Verify bwan0 appears on Link Aggregation Group Page. LAN0 should be the LAN-IF interfaces. Create Link Aggregation Group blan0 with lan0 and lan1.
                Apply blan0 as a LAN-if interface with IP address on Deployment page. Verify blan0 appears on Link Aggregation Group Page and tcp, icmp and udp traffic pass-through. Bwan0 should be deployed as a WAN-if."
    feature: Link Aggregation
    author: rbaranwal
    """

    def test_tc_02_link_aggregation_bwan0_blan0_passthrough(self):
        self.del_interface(self.sp1, "blan0")
        self.deleteChannelGroup(channel_group="blan0")
        self.AddChannelGroup(channel_group="blan0", portlist=self.blan0_param['portlist'])
        self.add_interface("blan0", self.blan0_param['ip'], rtr_id=self.blan0_param['router_id'], lan_wan_side="lan")
        self.verify_deployment_params(self.dep_params_blan0)

        self.del_interface(self.sp1, "bwan0")
        self.deleteChannelGroup(channel_group="bwan0")
        self.AddChannelGroup(channel_group="bwan0", portlist=self.bwan0_param['portlist'])
        self.add_interface("bwan0", self.bwan0_param['ip'], rtr_id=self.bwan0_param['router_id'], lan_wan_side="wan", wanNexthop=self.bwan0_param['wanNexthop'],update_dep = self.dep_params_bwan0["bwan0"][0]["bwan0"][0])
        self.verify_deployment_params(self.dep_params_bwan0)

        channelgroups = self.getChannelGroup()
        assert_true('blan0' in channelgroups)
        assert_true(channelgroups['blan0']['portlist'] == self.blan0_param['portlist'])
        assert_true('bwan0' in channelgroups)
        assert_true(channelgroups['bwan0']['portlist'] == self.bwan0_param['portlist'])

        self.enableSubnetSharing(self.sps)
        self.configurePassthroughUnshaped()

        self.sendallTraffic(src=self.tg_client['name'], dst=self.tg_server['name'], src_ip=self.src_ip, dst_ip=self.dst_ip,
                            tcp_ports=[2345], ping=False, tcp_traffic_duration=500)
        self.step.genInfo("Waiting for 60 secs")
        time.sleep(60)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'pass-through-unshaped'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': 'tcp'
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sp1, port=2345, multiple_details=True,
                                          expected_flow_details=expected_flow_details))
        self.abortTraffic()

        self.sendallTraffic(src=self.tg_client['name'], dst=self.tg_server['name'], src_ip=self.src_ip,
                            dst_ip=self.dst_ip, ping=False,
                            udp_ports=[2345], udp_traffic_duration=500)
        self.step.genInfo("Waiting for 60 secs")
        time.sleep(60)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'pass-through-unshaped'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': 'udp'
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sp1, port=2345, multiple_details=True,
                                          expected_flow_details=expected_flow_details))
        self.abortTraffic()

        self.sendallTraffic(src=self.tg_client['name'], dst=self.tg_server['name'], src_ip=self.src_ip,
                            dst_ip=self.dst_ip)
        self.step.genInfo("Waiting for 60 secs")
        time.sleep(60)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'pass-through-unshaped'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': 'icmp'
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sp1, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))
        self.abortTraffic()

    def tearDown(self):
        self.abortTraffic()
        self.step.genStep("Delete configured route policies")
        for spsession in self.allspsessions:
            deleteRoutePolicies(spsession)
