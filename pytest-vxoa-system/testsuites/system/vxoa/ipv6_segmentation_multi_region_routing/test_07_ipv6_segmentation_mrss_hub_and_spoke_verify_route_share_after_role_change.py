from operator import index
from unittest import TestCase

import pytest
import os,sys
from api.common.temp_dependency import *
from api.common.apmgm_dependency import *
from api.common.vrcli import *


pytestmark = [pytest.mark.ipv6_segmentation_mrss_routing,pytest.mark.test_07_ipv6_segmentation_mrss_hub_and_spoke_verify_route_share_after_role_change]

class test07ipv6segmentationmrsshubandspokeverifyrouteshareafterrolechange(SystemVxoaIpv6SegmentationMrssTemp,TestCase):
    """
    Ipv6 Segmentation Mrss
    Description:Verify route share between regions after HUB role changed spoke and vice versa
    Supported Version: <redacted-ip>+
    Category/group:routing
    Feature:ipv6 segmentation
    author: shankar

    steps:
        1. Swap the roles of HUB and spoke in Region B ECVD and ECVC
        2. Update ipsla dns address for ipv6 in bio
        3. Verify tunnel peering after role change
        4. Verify RegionB updated Hub ECVC and spoke ECVE ipv6 routes with updated metric are shared with HUB ECVA and other spoke ECVF in RegionA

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


    def test_07_ipv6_segmentation_mrss_hub_and_spoke_verify_route_share_after_role_change(self):
        self.step.genStep("Swap the roles of HUB and spoke in Region B ECVD and ECVC")

        self.gmsrest.removeApplyOverlay()
        time.sleep(30)
        self.unconfigHub(nepks=[self.nepks[2],self.nepks[3]])

        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.nepks[2],
                           post_data={"id": self.nepks[2], "networkRole": 1})

        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.nepks[3],
                           post_data={"id": self.nepks[3], "networkRole": 0})
        time.sleep(60)
        overlay_id=self.get_overlay_id(self.overlay_name)
        self.gmsrest.addApplyOverlays(nepk=self.nepks, overlayid=overlay_id)
        self.step.genStep("Update ipsla dns address for ipv6")
        self.update_ipsla_with_ipv6_dns()
        time.sleep(60)
        self.step.genStep("Verify tunnel peering after role change")
        self.verifyTunnelsUpCount([self.spsessions[1]], max_tun=4, loops=10, interval=15)
        self.verifyTunnelsUpCount([self.spsessions[3]], max_tun=2, loops=10, interval=15)
        self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=4, loops=10, interval=15)
        self.verifyTunnelsUpCount([self.spsessions[2]], max_tun=8, loops=10, interval=15)
        self.verifyTunnelsUpCount([self.spsessions[4]], max_tun=4, loops=10, interval=15)
        self.verifyTunnelsUpCount([self.spsessions[5]], max_tun=2, loops=10, interval=15)

        self.step.genStep("Verify RegionB updated Hub ECVC and spoke ECVE ipv6 routes with updated metric are shared with HUB ECVA and other spoke ECVF in RegionA")
        self.verifyRoutes(self.nepks[0], [self.regionB_ip6_subnet[0]],
                          [[{'metric': 50, 'peername': self.sp_names[2]}]],segment=str(self.segment_ids[0]))
        self.verifyRoutes(self.nepks[0], [self.regionB_ip6_subnet[2]],
                          [[{'metric': 100, 'peername': self.sp_names[2]}]])

    def tearDown(self):
        clearAllTgInfos(self.tgs)
        clearAllVRInfo(self.vrs)
        for ses in self.spsessions:
            ses.execute('active-flows reset-all')
            ses.close()


