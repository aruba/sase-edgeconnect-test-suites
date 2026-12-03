from operator import index
from unittest import TestCase

import pytest
import os,sys
from api.common.temp_dependency import *
from api.common.apmgm_dependency import *
from api.common.vrcli import *


pytestmark = [pytest.mark.ipv6_segmentation_mrss_routing,pytest.mark.test_06_ipv6_segmentation_mrss_hub_and_spoke_verify_route_share_after_reboot]

class test06ipv6segmentationmrsshubandspokeverifyrouteshareafterreboot(SystemVxoaIpv6SegmentationMrssTemp,TestCase):
    """
    Ipv6 Segmentation Mrss
    Description:Verify Route sharing in different region after appliance reboot.
    Supported Version: <redacted-ip>+
    Category/group:routing
    Feature:ipv6 segmentation
    author: shankar

    steps:
        1. Reboot HUB and spoke in regionB
        2. Verify RegionB HUB1 ECVD ipv4 routes are shared with spoke ECVF in  RegionA via HUB2 ECVB
        3. Verify RegionB HUB1 ECVD ipv6 routes are shared with spoke ECVF in  RegionA via HUB2 ECVB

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
        self.regionA_ipv4_subnets= [self.tb_para["TGA3-ETH1"],self.tb_para["TGB1-ETH1"],self.tb_para["TGF2-ETH1"]]
        self.regionB_ipv4_subnets = [self.tb_para["TGC3-ETH1"],self.tb_para["TGD1-ETH1"],self.tb_para["TGE2-ETH1"]]
        self.regionA_ipv6_subnets=[self.tb_para['TGA3-ETH1-V6'],self.tb_para['TGB1-ETH1-V6'],self.tb_para['TGF2-ETH1-V6']]
        self.regionB_ipv6_subnets = [self.tb_para['TGC3-ETH1-V6'],self.tb_para['TGD1-ETH1-V6'],self.tb_para['TGE2-ETH1-V6']]
        self.regionA_subnet=self.formatRoutes(self.regionA_ipv4_subnets,ip_version='ipv4')
        self.regionA_ip6_subnet=self.formatRoutes(self.regionA_ipv6_subnets,ip_version='ipv6')
        self.regionB_subnet=self.formatRoutes(self.regionB_ipv4_subnets,ip_version='ipv4')
        self.regionB_ip6_subnet=self.formatRoutes(self.regionB_ipv6_subnets,ip_version='ipv6')


    def test_06_ipv6_segmentation_mrss_hub_and_spoke_verify_route_share_after_reboot(self):
        self.step.genStep("Reboot HUB and spoke in regionB")
        self.appliance_reboot(index=5)
        self.appliance_reboot(index=3)
        time.sleep(60)
        self.step.genStep("Verify RegionB HUB1 ECVD ipv4 routes are shared with spoke ECVF in  RegionA via HUB2 ECVB")
        self.verifyRoutes(self.nepks[4], [self.regionB_subnet[2]],
                          [[{'metric': 160, 'peername': self.sp_names[1]}],
                           [{'metric': 150, 'peername': self.sp_names[0]}]], num=2)
        self.step.genStep("Verify RegionB HUB1 ECVD ipv6 routes are shared with spoke ECVF in  RegionA via HUB2 ECVB")
        self.verifyRoutes(self.nepks[4], [self.regionB_ip6_subnet[2]],
                          [[{'metric': 160, 'peername': self.sp_names[1]}],
                           [{'metric': 150, 'peername': self.sp_names[0]}]], num=2)


    def tearDown(self):
        clearAllTgInfos(self.tgs)
        clearAllVRInfo(self.vrs)
        for ses in self.spsessions:
            ses.execute('active-flows reset-all')
            ses.close()


