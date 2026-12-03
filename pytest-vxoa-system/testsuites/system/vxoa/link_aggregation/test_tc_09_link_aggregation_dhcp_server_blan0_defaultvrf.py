import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_link_aggregation,
    pytest.mark.test_tc_09_link_aggregation_dhcp_server_blan0_defaultvrf
]
class TestLinkAggregationbwan0blan0DHCP(SystemLinkAggregationTemp, TestCase):
    """
    VXOA-60328: Testcase to verify dhcp server over blan0 with default vrf and non-default vrf
    feature: Link Aggregation
    author: rbaranwal
    """

    def init(self):
        self.act_mac = '00:ee:09:be:72:d6'
        self.tg_int = 'bond0'
        self.ipstart_host = '120'
        self.ipend_host = '130'
        self.updateMGMTServices(self.sp1, dhcrelay="blan0")

    def test_tc_09_link_aggregation_dhcp_server_blan0_defaultvrf(self):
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

        self.sp_int = "blan0"
        self.ip_prefix = self.tg_client['datapath_ip']
        self.step.genStep(
            "Configure blan0 as DHCP server on web deployment page:")
        self.configureDHCPServer(self.sp1, self.sp_int, ipstart=self.ipstart_host, ipend=self.ipend_host)
        self.verifyDHCPProcessOnAppliance(self.sp1)
        self.verifyDHCPRequestPackage(self.tg_client, self.tg_int)

        #self.configureDHCPServer(self.sp2, 'blan0', ipstart='120', ipend='120')
        # Start DHCP server on lanem4
        self.sp_int = "blan0"
        self.ip_prefix = self.tg_client['datapath_ip']
        self.startDHCPserverOnTG(self.tg_server)
        self.configureDHCPRelay(self.sp1, self.sp_int, self.dst_ip)
        self.verifyDHCPRequestPackage(self.tg_client, self.tg_int)

        self.sp_int = "bwan0"
        self.ip_prefix = self.tg_client['datapath_ip']
        self.startDHCPserverOnTG(self.tg_server)
        self.configureDHCPRelay(self.sp1, self.sp_int, self.dst_ip)
        self.verifyDHCPRequestPackage(self.tg_client, self.tg_int)

        self.add_segments()
        self.add_zones()
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sp1)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(self.sp2)  # This is called to set labels, vrfs, fwmodes and zones on interfaces

        self.sp_int = "blan0"
        self.ip_prefix = self.tg_client['datapath_ip']
        self.step.genStep(
            "Configure blan0 as DHCP server on web deployment page:")
        self.configureDHCPServer(self.sp1, self.sp_int, ipstart=self.ipstart_host, ipend=self.ipend_host)
        self.verifyDHCPProcessOnAppliance(self.sp1)
        self.verifyDHCPRequestPackage(self.tg_client, self.tg_int)

        self.sp_int = "blan0"
        self.ip_prefix = self.tg_client['datapath_ip']
        self.startDHCPserverOnTG(self.tg_server)
        self.configureDHCPRelay(self.sp1, self.sp_int, self.dst_ip)
        self.verifyDHCPRequestPackage(self.tg_client, self.tg_int)

        #self.configureDHCPServer(self.sp2, 'blan0', ipstart='120', ipend='120')
        # Start DHCP server on lanem4


    def tearDown(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.delete_segments()
        self.disable_vrf()



