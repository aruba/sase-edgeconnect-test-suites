import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_link_aggregation,
    pytest.mark.test_tc_05_link_aggregation_bwan1_blan1_passthrough
]
class TestLinkAggregationbwan1blan1Passthrough(SystemLinkAggregationTemp, TestCase):
    """
    VXOA-60326: Create Link Aggregation Group bwan1 with wan2 and wan3. Apply bwan1 as a WAN-if interface with IP address on Deployment page. Verify bwan1 appears on Link Aggregation Group Page. Create Link Aggregation Group blan1 with lan2 and lan3. Apply blan1 as a LAN-if interface with IP address on Deployment page. Verify blan1 appears on Link Aggregation Group Page and tcp, icmp and udp traffic can pass-through tunnel.
    feature: Link Aggregation
    author: rbaranwal
    """

    def init(self):
        self.src_ip = self.src_ip1
        self.dst_ip = self.dst_ip1
        self.expected_tcp_flow_details = [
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
        self.expected_udp_flow_details = [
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
        self.expected_icmp_flow_details = [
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

    def test_tc_05_link_aggregation_bwan1_blan1_passthrough(self):

        self.del_interface(self.sp1, "blan1")
        self.deleteChannelGroup(channel_group="blan1")
        self.AddChannelGroup(channel_group="blan1", portlist=self.blan1_param['portlist'])
        self.add_interface("blan1", self.blan1_param['ip'], rtr_id=self.blan1_param['router_id'], lan_wan_side="lan")
        self.verify_deployment_params(self.dep_params_blan1)

        self.del_interface(self.sp1, "bwan1")
        self.deleteChannelGroup(channel_group="bwan1")
        self.AddChannelGroup(channel_group="bwan1", portlist=self.bwan1_param['portlist'])
        self.add_interface("bwan1", self.bwan1_param['ip'], rtr_id=self.bwan1_param['router_id'], lan_wan_side="wan",
                           wanNexthop=self.bwan1_param['wanNexthop'],
                           update_dep=self.dep_params_bwan1["bwan1"][0]["bwan1"][0])
        self.verify_deployment_params(self.dep_params_bwan1)

        channelgroups = self.getChannelGroup()
        assert_true('blan1' in channelgroups)
        assert_true(channelgroups['blan1']['portlist'] == self.blan1_param['portlist'])
        assert_true('bwan1' in channelgroups)
        assert_true(channelgroups['bwan1']['portlist'] == self.bwan1_param['portlist'])

        self.enableSubnetSharing(self.sps)
        self.configurePassthroughUnshaped()
        self.vxoalinkaggregationvalidation()

    def tearDown(self):
        self.abortTraffic()
        self.step.genStep("Delete configured route policies")
        for spsession in self.allspsessions:
            deleteRoutePolicies(spsession)
