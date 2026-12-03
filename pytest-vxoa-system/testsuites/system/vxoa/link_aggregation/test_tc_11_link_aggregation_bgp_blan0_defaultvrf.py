import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_link_aggregation,
    pytest.mark.test_tc_11_link_aggregation_bgp_blan0_defaultvrf
]
class TestLinkAggregationblan0BGP(SystemLinkAggregationTemp, TestCase):
    """
    VXOA-VXOA-60330: Testcase to verify bgp over blan0 with default vrf and non-default vrf
    feature: Link Aggregation
    author: rbaranwal
    """

    def test_tc_11_link_aggregation_bgp_blan0_defaultvrf(self):
        self.configureBGPonTG(self.tg_server)
        self.configureBGP(self.sp2)
        self.configureBGPNeighbour(self.sp2, "blan0",self.dst_ip, asn='2')
        time.sleep(60)
        self.verifyBGPNeighbourState(self.sp2)
        self.clearConfiguredBGPNeighbour(self.sp2)
        self.clearBGPconfig(self.sp2)

        self.add_segments()
        self.add_zones()
        self.enableSubnetSharing_vrf(self.sps)

        self.configureBGPonTG(self.tg_server)
        self.configureBGP(self.sp2)
        self.configureBGPNeighbour(self.sp2, "blan0", self.dst_ip, asn='2')
        time.sleep(60)
        self.verifyBGPNeighbourState(self.sp2)
        self.clearConfiguredBGPNeighbour(self.sp2)
        self.clearBGPconfig(self.sp2)

        self.update_deployment_profile_vrf(
            self.sp1)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(
            self.sp2)  # This is called to set labels, vrfs, fwmodes and zones on interfaces

        vrf_id = self.get_segment_id(segment=self.drive_data['dep_vrfs'][1])
        self.configureBGPonTG(self.tg_server)
        self.configureBGP(self.sp2, vrf_id=vrf_id)
        self.configureBGPNeighbour(self.sp2, "blan0", self.dst_ip, asn='2', vrf_id=vrf_id)
        time.sleep(60)
        self.verifyBGPNeighbourState(self.sp2, vrf_id=vrf_id)
        self.clearConfiguredBGPNeighbour(self.sp2, vrf_id=vrf_id)
        self.clearBGPconfig(self.sp2, vrf_id=vrf_id)

    def tearDown(self):
        self.delete_segments()
        self.disable_vrf()



