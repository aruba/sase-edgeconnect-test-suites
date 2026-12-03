import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_link_aggregation,
    pytest.mark.test_tc_01_link_aggregation_bwan0_blan0
]
class TestLinkAggregationbwan0blan0Overlay(SystemLinkAggregationTemp, TestCase):
    """
    VXOA-60322: "Testcase to Create Link Aggregation Group bwan0 with wan0 and wan1. Apply bwan0 as a WAN-if interface with IP address on Deployment page.
                Verify bwan0 appears on Link Aggregation Group Page. LAN0 should be the LAN-IF interfaces and to  create Link Aggregation Group blan0 with lan0 and lan1.
                Apply blan0 as a LAN-if interface with IP address on Deployment page. Verify blan0 appears on Link Aggregation Group Page and tcp, icmp and udp traffic pass-through. Bwan0 should be deployed as a WAN-if."
    feature: Link Aggregation
    author: rbaranwal
    """
    def init(self):
        self.expected_tcp_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': self.ol_tunnel
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Egress interface',
             'value': 'Bonded Tunnel'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': self.ol_name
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
             'value': self.ol_tunnel
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Egress interface',
             'value': 'Bonded Tunnel'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': self.ol_name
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
             'value': self.ol_tunnel
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Egress interface',
             'value': 'Bonded Tunnel'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': self.ol_name
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': 'icmp'
             }
        ]
    def test_tc_01_link_aggregation_bwan0_blan0(self):

        self.del_interface(self.sp1, "blan0")
        self.deleteChannelGroup(channel_group="blan0")
        self.AddChannelGroup(channel_group="blan0", portlist=self.blan0_param['portlist'])
        self.add_interface("blan0", self.blan0_param['ip'], rtr_id=self.blan0_param['router_id'], lan_wan_side="lan")
        self.update_deployment_profile(sp=self.sp1, label_update=True, interfaces=["blan0"], labels=[self.drive_data['dep_labels'][1]])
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
        BIOdetail = {'name': "Catchall",
                     "useBackupOnBrownout": True, 'brownoutThresholds': {'loss': 0.0, 'jitter': 0, 'latency': 0},
                     'wanPorts': {"primary": ['1'], "backup": []},
                     'boostTraffic': True,
                     'bondingPolicy': 1,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay"]},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO="Catchall", sps=[self.sp1, self.sp2])

        self.verifyTunnelsUpCount(self.allspsessions, max_tun=2, loops=60, passthroughinclude=False)
        self.vxoalinkaggregationvalidation()

        # bring down lan interface, and verify blan0 is still up
        for port in self.blan0_param['portlist'].split(','):
            self.down_interface(self.sp1, port)
            assert_true(self.getInterfacestatus(self.sp1, 'blan0'))
            self.up_interface(self.sp1, port)

        # bring down wan interface, and verify bwan0 is still up
        for port in self.bwan0_param['portlist'].split(','):
            self.down_interface(self.sp1, port)
            assert_true(self.getInterfacestatus(self.sp1, 'bwan0'))
            self.up_interface(self.sp1, port)

    def tearDown(self):
        self.abortTraffic()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()



