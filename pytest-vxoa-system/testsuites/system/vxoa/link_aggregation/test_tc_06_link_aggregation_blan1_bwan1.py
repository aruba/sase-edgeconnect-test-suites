import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_link_aggregation,
    pytest.mark.test_tc_06_link_aggregation_blan1_bwan1,
    pytest.mark.skip()
]
class TestLinkAggregationLanInterfacesLan0(SystemLinkAggregationTemp, TestCase):
    """
    VXOA-xxxx:
    author: rbaranwal
    """
    def init(self):
        self.dep_params_blan0 = {
            "appliance": self.sp1,
            "blan0": [{
                "ip": self.bwan0_param['ip'],
                "blan0": [{
                    "label": self.bwan0_param['label'],
                    "vrf": 'Default',
                    "zone": 'Default'}]}]}
        self.dep_params_bwan0 = {
            "appliance": self.sp1,
            "bwan0": [{
                "ip": self.blan0_param['ip']}]}


    def test_tc_06_link_aggregation_blan1_bwan1(self):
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

        self.del_interface(self.sp1, "blan0")
        self.del_interface(self.sp1, "bwan0")
        self.deleteChannelGroup(channel_group="blan0")
        self.deleteChannelGroup(channel_group="bwan0")


        self.AddChannelGroup(channel_group="blan0", portlist=self.bwan0_param['portlist'])
        self.AddChannelGroup(channel_group="bwan0", portlist=self.blan0_param['portlist'])


        self.add_interface("bwan0", self.blan0_param['ip'], rtr_id=self.blan0_param['router_id'], lan_wan_side="lan")
        self.verify_deployment_params(self.dep_params_bwan0)


        self.add_interface("blan0", self.bwan0_param['ip'], rtr_id=self.bwan0_param['router_id'], lan_wan_side="wan", wanNexthop=self.bwan0_param['wanNexthop'],update_dep = self.dep_params_blan0["blan0"][0]["blan0"][0])
        self.verify_deployment_params(self.dep_params_blan0)

        channelgroups = self.getChannelGroup()
        assert_true('blan0' in channelgroups)
        assert_true(channelgroups['blan0']['portlist'] == self.bwan0_param['portlist'])
        assert_true('bwan0' in channelgroups)
        assert_true(channelgroups['bwan0']['portlist'] == self.blan0_param['portlist'])

        self.verifyTunnelsUpCount(self.allspsessions, max_tun=2, loops=120, passthroughinclude=False)

        self.sendallTraffic(src=self.tg_client['name'], dst=self.tg_server['name'], src_ip=self.src_ip, dst_ip=self.dst_ip,
                            tcp_ports=[2345], ping=False, tcp_traffic_duration=500)
        self.step.genInfo("Waiting for 60 secs")
        time.sleep(60)
        expected_flow_details = [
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
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sp1, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))
        self.abortTraffic()


    def tearDown(self):
        self.abortTraffic()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.del_interface(self.sp1, "blan0")
        self.del_interface(self.sp1, "bwan0")


