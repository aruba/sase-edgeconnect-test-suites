from unittest import TestCase

import pytest
import os,sys
from api.common.temp_dependency import *
from api.common.apmgm_dependency import *
from api.common.vrcli import *


pytestmark = [pytest.mark.ipv6_segmentation_mrss_routing,pytest.mark.test_04_ipv6_segmentation_mrss_hub_and_spoke_verify_bgp_route_share_in_different_region]

class test04ipv6segmentationmrsshubandspokeverifybgprouteshareindifferentregion(SystemVxoaIpv6SegmentationMrssTemp,TestCase):
    """
    Ipv6 Segmentation MRSS
    Description:Verify bgp route sharing between spokes in different region via hubs with segmentation enabled
    Supported Version: <redacted-ip>+
    Category/group:routing
    Feature:ipv6 segmentation
    author: shankar

    steps:
        1. Update route redistribution maps to allow all routes to be redistributed in both direction
        2. Configure BGP in Spoke ECVE and advertise ipv6 subnet to HUB1 ECVD in RegionB
        3. Verify RegionB ECVE BGP routes are shared with spoke ECVF in  RegionA via HUB2 ECVB
        4. Verify RegionB ECVB BGP routes are shared with HUB ECVD in RegionB
        5. Verify RegionB ECVB BGP routes are shared with spoke ECVC in RegionB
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
        self.vr_asn = "1000"
        self.ec_asn= "10"
        self.bgp_ip=[self.tb_para["VR1-GIGABITETHERNET1-V6"],self.tb_para["TGE1-ETH1-V6"]]
        self.bgp_subnet = self.formatRoutes(self.bgp_ip, ip_version='ipv6')

        self.bgp_data = {"SQA-AUTO23-ECVE": {"rtr_id": self.drive_data["vr1_rtr_id"][0], "asn": "10", "nbr": [
            {"ip": self.tb_para["VR1-GIGABITETHERNET1-V6"], "asn": "1000", "interface": "lan0:1"}]}}


    def test_04_ipv6_segmentation_mrss_hub_and_spoke_verify_bgp_route_share_in_different_region(self):
        self.step.genStep("Update route redistribution maps to allow all routes to be redistributed in both direction")
        self.update_default_rtmap(self.sps[5])
        self.update_default_rtmap(self.sps[4])
        self.step.genStep("Configure BGP in Spoke ECVE and advertise ipv6 subnet %s to HUB1 ECVD in RegionB" % self.bgp_subnet[1])
        self.config_vr_bgp(self.vrs[0])
        self.configure_bgp()
        self.step.genStep("Verify RegionB ECVE BGP routes are shared with spoke ECVF in  RegionA via HUB2 ECVB")
        self.verifyRoutes(self.nepks[0], [self.bgp_subnet[1]],
                          [[{'metric': 120, 'peername': self.sp_names[3]}]])
        self.verifyRoutes(self.nepks[4], [self.bgp_subnet[1]],
                          [[{'metric': 170, 'peername': self.sp_names[0]}],[{'metric': 180, 'peername': self.sp_names[1]}]],num=2)
        self.step.genStep("Verify RegionB ECVB BGP routes are shared with HUB ECVD in RegionB")
        self.verifyRoutes(self.nepks[3], [self.bgp_subnet[1]],
                          [[{'metric': 70, 'peername': self.sp_names[5]}]])

        self.step.genStep("Verify RegionB ECVB BGP routes are shared with spoke ECVC in RegionB")
        self.verifyRoutes(self.nepks[2], [self.bgp_subnet[1]],
                          [[{'metric': 120, 'peername': self.sp_names[3]}]])


    def update_default_rtmap(self,appliance):
        "update reoute redistrubution maps of subnet share,bgp_inbound and bgp_outbound"
        subshare_out_maps = applianceGetBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, appliance)
        subshare_out_maps["default_rtmap_to_subsh"]["prio"]["65525"]["set"]["action"]="permit"
        subshare_out_maps["default_rtmap_to_subsh"]["prio"]["65535"]["set"]["action"] = "permit"
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, subshare_out_maps, appliance)

        # update bgp inbound redistribution
        bgp_inbound=applianceGetBySp(RestURL.ROUTE_REDIST_MAP_BGP_IN,appliance)
        bgp_inbound["default_rtmap_bgp_inbound_br"]["prio"]["65535"]["set"]["action"] = "permit"
        bgp_inbound["default_rtmap_bgp_inbound_pe"]["prio"]["65535"]["set"]["action"] = "permit"
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_BGP_IN, bgp_inbound,appliance)




    def config_vr_bgp(self,vr):
        self.clear_buffer(vr["vr_sess"])
        vr["vr_sess"].execute("config terminal\n")
        self.step.genStep("adding configuration in %s" % vr["name"])
        vr["vr_sess"].execute(f"router bgp {self.vr_asn}\n")
        vr["vr_sess"].execute(f'neighbor {self.tb_para["ECVE-LAN0-V6"]} remote-as {self.ec_asn}\n')
        vr["vr_sess"].execute(f"address-family ipv6\n")
        vr["vr_sess"].execute(f'neighbor {self.tb_para["ECVE-LAN0-V6"]} activate\n')
        vr["vr_sess"].execute(f"network {self.bgp_subnet[1]}\n")
        vr["vr_sess"].execute("exit\n")
        out = vr["vr_sess"].execute("commit\n")
        time.sleep(4)
        if "Commit failed" in out:
            vr["vr_sess"].execute("exit discard\n")
        else:
            vr["vr_sess"].execute("save\n")
            time.sleep(2)
            vr["vr_sess"].execute("exit\n")

    def configure_bgp(self):
        """configure bgp in all appliances"""
        sp_index = 0
        for ec,bg in self.bgp_data.items():
            self.step.genStep("Configure bgp on appliance %s in vrf %s" % (ec, self.default_vrf))
            default_vrf_bgp_config = {"rtr_id": bg["rtr_id"], "asn": bg["asn"]}
            self.config_bgp_on_sp(self.sps[5], vrfname=self.default_vrf, **default_vrf_bgp_config)
            self.step.genStep("Configure bgp neighbour on appliance %s for vrf %s" % ("ecva1", self.default_vrf))
            lst_index = 0
            for i in bg["nbr"]:
                self.data= {
                        'self': i["ip"],
                        'as_override': False,
                        'bfd_desired': False,
                        'directly_connected': True,
                        'enable': True,
                        'evpn': False,
                        'gms_marked': False,
                        'hold': 90,
                        'ka': 30,
                        'lcl_interface': i["interface"],
                        'next_hop_self': False,
                        'password': '',
                        'remote_as': i["asn"],
                        'rtmap_inbound': 'default_rtmap_bgp_inbound_br',
                        'rtmap_outbound': 'default_rtmap_bgp_outbound_br',
                        'store_received_routes': False,
                        'type': 'Branch'
                      }
                self.config_bgp_neighbor_on_sp(self.sps[5], vrfname=self.default_vrf,data=self.data)
                time.sleep(60)
                self.step.genStep("Verify bgp neighbor state %s"%i["ip"])
                self.validate_bgp(self.sps[5],i["ip"])
                lst_index=lst_index+1
            sp_index=sp_index+1

    def tearDown(self):
        self.bgp_cleanup(self.bgp_data)
        self.vrs[0]["vr_sess"].execute("config terminal\n")
        self.vrs[0]["vr_sess"].execute(f"no router bgp {self.vr_asn}\n")
        self.vrs[0]["vr_sess"].execute(f"exit\n")
        clearAllTgInfos(self.tgs)
        clearAllVRInfo(self.vrs)
        for ses in self.spsessions:
            ses.execute('active-flows reset-all')
            ses.close()

