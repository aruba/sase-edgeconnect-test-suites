from unittest import TestCase

import pytest
import os,sys
from api.common.temp_dependency import *
from api.common.apmgm_dependency import *
from api.common.vrcli import *


pytestmark = [pytest.mark.ipv6_segmentation_mrss_routing,pytest.mark.test_02_ipv6_segmentation_mrss_hub_and_spoke_verify_route_share_in_same_region]

class test02ipv6segmentationmrsshubandspokeverifyrouteshareinsameregion(SystemVxoaIpv6SegmentationMrssTemp,TestCase):
    """
    Ipv6 Segmentation mrss routing
    Description: Verify route share between hub and spoke in same region
    Supported Version: <redacted-ip>+
    Category/group: routing
    Feature: ipv6 segmentation
    author: shankar

    steps:
        1. Verify RegionB HUB1 ECVD ipv4 routes are shared with spoke ECVE in same region
        2. Verify RegionB HUB1 ECVD ipv6 routes are shared with spoke ECVE in same region
        3. Verify RegionB spoke ECVC ipv4 routes are shared with HUB ECVD and other spoke ECVE in same region
        4. Verify RegionB spoke ECVC ipv6 routes are shared with HUB ECVD and other spoke ECVE in same region
        5. Verify RegionB spoke1 ECVC ipv4 routes are shared with spoke2 ECVE and in same region via hub ecvd
        6. Verify RegionB spoke1 ECVC ipv6 routes are shared with spoke2 ECVE and in same region via hub ecvd
        7. Verify RegionA HA HUB's ECVA and ECVB learned ipv4 routes are shared with Spoke ECVF in same region via HUB1 ecvd
        8. Verify RegionA HA HUB's ECVA and ECVB learned routes ipv6 routes are shared with Spoke ECVF in same region via HUB1 ecvd
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.components = ApMgmGlobals.getTestbed().testbed["components"]
        self.tb_para = ApMgmGlobals.getTestbed().testbed["parameters"]
        self.tg_names = ["SQA-AUTO23-TGA1", "SQA-AUTO23-TGA3", "SQA-AUTO23-TGB1", "SQA-AUTO23-TGC2", "SQA-AUTO23-TGC3",
                         "SQA-AUTO23-TGD1"]
        self.sp_names = ["SQA-AUTO23-ECVA", "SQA-AUTO23-ECVB", "SQA-AUTO23-ECVC", "SQA-AUTO23-ECVD", "SQA-AUTO23-ECVF",
                         "SQA-AUTO23-ECVE"]
        self.vr_names = ["SQA-AUTO23-VR1", "SQA-AUTO23-VR2"]
        self.default_vrf="Default"
        self.segments=self.drive_data['all_segments']
        self.zone=self.drive_data['all_zones']
        self.wan_interface=["wan0","wan1","wan2"]
        self.lan_interface=["lan0","lan2"]
        self.src_ip=self.tb_para["TGA1-ETH1"]
        self.dest_ip=self.tb_para["TGB1-ETH1"]
        self.overlay_name="ipv6_segment"
        self.traffic_type = "ping"
        self.ip_type = 'ipv6'
        self.static_routes = self.drive_data['static_routes']
        self.ipv6_static_routes = self.drive_data['ipv6_static_routes']
        self.c3_spoke2_ips = [self.static_routes[-1]]
        self.c3_spoke2_ipv6= [self.ipv6_static_routes[-1]]
        self.regionA_ipv4_subnets= [self.tb_para["TGA3-ETH1"],self.tb_para["TGB1-ETH1"],self.tb_para["TGF2-ETH1"]]
        self.regionB_ipv4_subnets = [self.tb_para["TGC3-ETH1"],self.tb_para["TGD1-ETH1"],self.tb_para["TGE2-ETH1"]]
        self.regionA_ipv6_subnets=[self.tb_para['TGA3-ETH1-V6'],self.tb_para['TGB1-ETH1-V6'],self.tb_para['TGF2-ETH1-V6']]
        self.regionB_ipv6_subnets = [self.tb_para['TGC3-ETH1-V6'],self.tb_para['TGD1-ETH1-V6'],self.tb_para['TGE2-ETH1-V6']]
        self.regionA_subnet=self.formatRoutes(self.regionA_ipv4_subnets,ip_version='ipv4')
        self.regionA_ip6_subnet=self.formatRoutes(self.regionA_ipv6_subnets,ip_version='ipv6')
        self.regionB_subnet=self.formatRoutes(self.regionB_ipv4_subnets,ip_version='ipv4')
        self.regionB_ip6_subnet=self.formatRoutes(self.regionB_ipv6_subnets,ip_version='ipv6')

    def test_02_ipv6_segmentation_mrss_hub_routes_on_spoke_in_same_region(self):
        self.step.genStep("Verify RegionB HUB1 ECVD learned ipv4 routes are shared with spoke ECVE in same region")
        self.verifyRoutes(self.nepks[5], [self.regionB_subnet[1]],
                          [[{'metric': 50, 'peername': self.sp_names[3]}]],segment=str(self.segment_ids[1]))
        self.step.genStep("Verify RegionB HUB1 ECVD learned ipv6 routes are shared with spoke ECVE in same region")
        self.verifyRoutes(self.nepks[5], [self.regionB_ip6_subnet[1]],
                          [[{'metric': 50, 'peername': self.sp_names[3]}]],segment=str(self.segment_ids[1]))

    def test_02a_ipv6_segmentation_mrss_verify_hub_and_spoke_route_share_in_same_region(self):
        self.step.genStep("Verify RegionB spoke ECVC ipv4 routes are shared with HUB ECVD and other spoke ECVE in same region")
        self.verifyRoutes(self.nepks[3], [self.regionB_subnet[0]],
                          [[{'metric': 50, 'peername': self.sp_names[2]}]],segment=str(self.segment_ids[0]))
        self.verifyRoutes(self.nepks[3], [self.regionB_subnet[2]],
                          [[{'metric': 50, 'peername': self.sp_names[5]}]],segment="0")
        self.step.genStep("Verify RegionB spoke ECVC ipv6 routes are shared with HUB ECVD and other spoke ECVE in same region")
        self.verifyRoutes(self.nepks[3], [self.regionB_ip6_subnet[0]],
                          [[{'metric': 50, 'peername': self.sp_names[2]}]],segment=str(self.segment_ids[0]))
        self.verifyRoutes(self.nepks[3], [self.regionB_ip6_subnet[2]],
                          [[{'metric': 50, 'peername': self.sp_names[5]}]],segment="0")
        self.step.genStep("Verify RegionB spoke1 ECVC ipv4 routes are shared with spoke2 ECVE and in same region via hub ecvd")
        self.verifyRoutes(self.nepks[5], [self.regionB_subnet[0]],
                          [[{'metric': 100, 'peername': self.sp_names[3]}]],segment=str(self.segment_ids[0]))
        self.step.genStep("Verify RegionB spoke1 ECVC ipv6 routes are shared with spoke2 ECVE and in same region via hub ecvd")
        self.verifyRoutes(self.nepks[5], [self.regionB_ip6_subnet[0]],
                          [[{'metric': 100, 'peername': self.sp_names[3]}]],segment=str(self.segment_ids[0]))

    def test_02b_ipv6_segmentation_mrss_verify_HA_hub_learned_routes_shared_to_spoke_in_same_region(self):
        self.step.genStep("Verify RegionA HA HUB's ECVA and ECVB learned ipv4 routes are shared with Spoke ECVF in same region via HUB1 ecvd")
        self.verifyRoutes(self.nepks[4], [self.regionB_subnet[1]],
                          [[{'metric': 100, 'peername': self.sp_names[0]}], [{'metric': 110, 'peername': self.sp_names[1]}]],segment=str(self.segment_ids[1]), num=2)
        self.step.genStep("Verify RegionA HA HUB's ECVA and ECVB learned routes ipv6 routes are shared with Spoke ECVF in same region via HUB1 ecvd")
        self.verifyRoutes(self.nepks[4], [self.regionB_ip6_subnet[1]],
                          [[{'metric': 100, 'peername': self.sp_names[0]}], [{'metric': 110, 'peername': self.sp_names[1]}]],segment=str(self.segment_ids[1]), num=2)



    def tearDown(self):
        clearAllTgInfos(self.tgs)
        clearAllVRInfo(self.vrs)
        for ses in self.spsessions:
            ses.execute('active-flows reset-all')
            ses.close()


