import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_link_aggregation,
    pytest.mark.test_tc_10_link_aggregation_ospf_blan0_defaultvrf
]
class TestLinkAggregationblan0OSPF(SystemLinkAggregationTemp, TestCase):
    """
    VXOA-60329: Testcase to verify ospf over blan0 with default vrf and non-default vrf
    feature: Link Aggregation
    author: rbaranwal
    """

    def test_tc_10_link_aggregation_ospf_blan0_defaultvrf(self):
        self.configureOSPFonTG(self.tg_server)
        self.configureOSPF(self.sp2)
        self.configureOSPFinterface(self.sp2, "blan0")
        time.sleep(60)
        self.verifyOSPFNeighbour(self.sp2)
        self.clearConfiguredOSPFinterfaces(self.sp2)
        self.clearOSPFconfig(self.sp2)

        self.add_segments()
        self.add_zones()
        self.enableSubnetSharing_vrf(self.sps)

        self.configureOSPFonTG(self.tg_server)
        self.configureOSPF(self.sp2)
        self.configureOSPFinterface(self.sp2, "blan0")
        time.sleep(60)
        self.verifyOSPFNeighbour(self.sp2)
        self.clearConfiguredOSPFinterfaces(self.sp2)
        self.clearOSPFconfig(self.sp2)

        self.update_deployment_profile_vrf(
            self.sp1)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(
            self.sp2)  # This is called to set labels, vrfs, fwmodes and zones on interfaces

        vrf_id = self.get_segment_id(segment=self.drive_data['dep_vrfs'][1])
        self.configureOSPFonTG(self.tg_server)
        self.configureOSPF(self.sp2, vrf_id=vrf_id)
        self.configureOSPFinterface(self.sp2, "blan0", vrf_id=vrf_id)
        time.sleep(30)
        self.verifyOSPFNeighbour(self.sp2, vrf_id=vrf_id)
        self.clearConfiguredOSPFinterfaces(self.sp2, vrf_id=vrf_id)
        self.clearOSPFconfig(self.sp2, vrf_id=vrf_id)


    def tearDown(self):
        self.delete_segments()
        self.disable_vrf()